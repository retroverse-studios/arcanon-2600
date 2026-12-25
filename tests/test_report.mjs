// The web page's readings against the cartridge's Python, and the shelf that keeps them.
//   node tests/test_report.mjs [HOW MANY READINGS]
import { execFileSync } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { parse, tell, link, cards } from "../site/report/reading.js";
import { put, take, back, read, merge, pack, MOST } from "../site/report/shelf.js";

const root = join(dirname(fileURLToPath(import.meta.url)), ".."), same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
let ok = true;
const say = (good, text) => { ok &&= good; console.log((good ? "  ok    " : "  FAIL  ") + text); };
const flat = (s) => s.toUpperCase().replaceAll(".", "").trim();

const cases = JSON.parse(execFileSync("python3", ["tools/web_data.py", "--cases", process.argv[2] || "2000"], { cwd: root, maxBuffer: 1 << 28 }));
const wrong = cases.filter((c) => {
  const t = tell(c.link), r = parse(c.link);
  return !(same(t.parts.map((p) => p.card), c.names) && same(t.parts.map((p) => +p.down), c.down) && same(t.parts.map((p) => p.words.toUpperCase()), c.words)
    && flat(t.answer) === flat(c.answer) && flat(t.reader ? [t.reader.hello, t.reader.first, t.reader.second, t.reader.adds, t.reader.card, t.reader.words].join(" ") : "") === flat(c.reader) && r.voice === c.voice && link(r.spread, r.cards, r.voice) === c.link);
});
say(!wrong.length, `${cases.length} readings: the cards, which way up, the words, the answer and the reader ${wrong.slice(0, 2).map((c) => c.link)}`);
say(cards.every((_, i) => existsSync(join(root, "site/img", `card-${String(i).padStart(2, "0")}.png`))), "every card has its picture");
say(["", "104000000000000", "0040000000000000", "6040000000000000", "5040000000000000", "1156000000000000", "1356000000000000", "2600004006000000", "2004204006000000", "1040001000000000", "2004005006000000", "20040100000000001", "abc", null, 5].every((t) => !parse(t))
  && parse("1155000000000000") && parse("2404004006000000") === null && parse("2404006008000000").voice === 2, "readings no cartridge could deal are refused");

const box = { m: {}, getItem(k) { return this.m[k] ?? null; }, setItem(k, v) { this.m[k] = String(v); } }, valid = (t) => !!parse(t);
const a = put(box, "t", { cards: "1040000000000000", asked: " Cake? " }), b = put(box, "t", { cards: "2004006008000000" });
say(same(read(box, "t").map((r) => r.id), [b.id, a.id]) && a.asked === "Cake?", "saved readings are listed, the newest first");
put(box, "t", { ...a, asked: "More cake?" });
say(read(box, "t").length === 2 && read(box, "t").find((r) => r.id === a.id).asked === "More cake?", "saving again changes the one there");
const file = pack("t", read(box, "t"), (r) => tell(r.cards)), gone = take(box, "t", a.id);
say(gone && read(box, "t").length === 1, "one is deleted");
back(box, "t", gone);
say(read(box, "t").length === 2 && read(box, "t")[1].id === a.id, "and put back where it was");
take(box, "t", a.id);
say(same(merge(box, "t", file, valid), { added: 1, had: 1, bad: 0 }) && read(box, "t").length === 2, "the archive brings it back, and nothing twice");
const evil = JSON.stringify({ reports: [{ id: 5, cards: a.cards }, { id: "x", cards: "9999999999999999" }, { id: "y", cards: a.cards, asked: "n".repeat(500), extra: "<b>" }, { id: "z" }, null] });
const got = merge(box, "t", evil, valid), y = read(box, "t").find((r) => r.id === "y");
say(got.added === 1 && got.bad === 4 && y.asked.length <= MOST && !("extra" in y), "an archive's bad lines are left out");
let threw = 0;
for (const t of ["not a file", "{}", "[]"]) try { merge(box, "t", t, valid); } catch { threw++; }
say(threw === 3, "a file that is not an archive is refused");
box.m.t = "broken{";
say(read(box, "t").length === 0, "storage that cannot be read is an empty shelf");
process.exit(ok ? 0 : 1);
