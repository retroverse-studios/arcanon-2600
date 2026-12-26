// report.html: the digits after the # become the cartridge's reading, and readings are kept on a shelf in the browser.
import { parse, tell, link, spreads, order, cards, voices } from "./reading.js";
import * as shelf from "./shelf.js";

const KEY = "arcanon-2600-readings", $ = (id) => document.getElementById(id);
const valid = (t) => !!parse(t);
let box = null, shown = null;               // shown: { id, cards, asked }
try { box = window.localStorage; } catch { /* a browser may refuse */ }

function el(tag, text, props) {             // text is always text: a question may hold anything
  const e = document.createElement(tag);
  if (text) e.textContent = text;
  return Object.assign(e, props);
}
function say(text, label, act) {
  const n = $("notice");
  n.replaceChildren(document.createTextNode(text));
  if (label) n.append(Object.assign(el("button", label, { type: "button", className: "btn" }), { onclick: () => { n.hidden = true; act(); } }));
  n.hidden = false;
}
const list = (r) => tell(r.cards).parts.map((p) => p.card).join(", ");

// ---------------------------------------------------------------- the reading
function draw() {
  const r = shown;
  $("report").hidden = !r;
  if (!r) return;
  const t = tell(r.cards);
  $("kind").textContent = t.spread;
  $("title").textContent = r.asked || "Your reading";
  document.title = `${r.asked || t.spread}: ARCANON for the Atari 2600`;
  $("asked").value = r.asked || "";
  $("parts").dataset.n = t.parts.length;
  $("parts").replaceChildren(...t.parts.map((p) => {
    const s = el("section", "", { className: "part" }), d = el("div");
    const i = el("img", "", { src: `img/card-${String(p.number).padStart(2, "0")}.png`, width: 336, height: 496, alt: "" });
    if (p.down) i.className = "down";
    d.append(el("p", p.place, { className: "place" }), el("h2", p.card), ...(p.down ? [el("p", "Upside down", { className: "also" })] : []), el("p", p.words + (/[.?!]$/.test(p.words) ? "" : ".")));
    s.append(i, d);
    return s;
  }));
  const w = t.reader, end = (s) => s + (/[.?!]$/.test(s) ? "" : ".");
  $("reader").hidden = !w;
  if (w) {
    const i = el("img", "", { src: `img/card-${String(w.number).padStart(2, "0")}.png`, width: 336, height: 496, alt: "" }), d = el("div");
    d.append(el("h2", "The reader looks at them all"), el("p", `${w.hello}. ${end(w.first)}`), el("p", end(w.second)), el("p", `${w.adds} ${w.card}. ${end(w.words)}`));
    const a = el("label", "Read by "), c = el("select", "", { id: "voice" });
    voices.forEach((n, k) => c.append(el("option", `the ${n.toLowerCase()} reader`, { value: k })));
    c.value = parse(r.cards).voice;
    c.onchange = () => {                    // the same cards, and another reader: the link changes with it
      const p = parse(r.cards);
      shown = { ...shown, asked: $("asked").value, cards: link(p.spread, p.cards, +c.value) };
      history.replaceState(null, "", "#" + shown.cards);
      draw();
      $("voice").focus();
    };
    a.append(c);
    d.append(a);
    $("reader").replaceChildren(d, i);
  }
  $("sharing").hidden = $("copying").hidden = false;
  $("copied").textContent = "";
  $("big").href = "https://arcanon.retroverse.studio/app/#" + r.cards;
  $("answer").textContent = t.answer;
  $("answer").hidden = !t.answer;
}

// ---------------------------------------------------------------- the shelf
function stock() {
  const all = box ? shelf.read(box, KEY).filter((r) => r && valid(r.cards)) : [];
  $("none").hidden = all.length > 0;
  $("export").disabled = !all.length;
  $("list").replaceChildren(...all.map((r) => {
    const li = el("li"), d = el("div"), a = el("a", r.asked || list(r), { href: "#" + r.cards });
    a.onclick = (e) => { e.preventDefault(); open(r); };
    d.append(a, el("small", (r.asked ? list(r) + ". " : "") + "Saved " + new Date(r.saved).toLocaleDateString()));
    const b = el("button", "Delete", { type: "button", className: "btn" });
    b.setAttribute("aria-label", "Delete " + (r.asked || list(r)));
    b.onclick = () => {
      const gone = shelf.take(box, KEY, r.id);
      if (shown && shown.id === r.id) shown.id = null;
      stock();
      if (gone) say(`Deleted: ${r.asked || list(r)}`, "Undo", () => { shelf.back(box, KEY, gone); if (shown && !shown.id && shown.cards === r.cards) shown.id = r.id; stock(); });
    };
    li.append(d, b);
    return li;
  }));
  return all;
}
function open(r) {
  shown = { ...r };
  history.pushState(null, "", "#" + r.cards);
  $("notice").hidden = true;
  draw();
  scrollTo(0, 0);
  $("title").focus({ preventScroll: true });
}
function fromLink() {
  const t = location.hash.slice(1);
  shown = null;
  $("notice").hidden = true;
  if (/^\d+$/.test(t)) {
    if (valid(t)) shown = (box && shelf.read(box, KEY).find((r) => r.cards === t)) || { id: null, cards: t, asked: "" };
    else say("That link does not hold a reading this page knows. Try pointing the camera at the code again.");
  }
  draw();
}

$("keep").onsubmit = (e) => {
  e.preventDefault();
  try {
    shown = shelf.put(box, KEY, { ...shown, asked: $("asked").value });
    draw();
    stock();
    say("Saved on this device.");
  } catch { say("This browser will not store anything for this page, so the reading cannot be saved. You can still print it, or keep the link."); }
};
$("print").onclick = () => print();

// ---------------------------------------------------------------- cards from a real pack
order.forEach((i) => $("spread").append(el("option", spreads[i].name, { value: i })));
$("spread").value = 1;
function rows() {
  const s = spreads[+$("spread").value], was = [...$("rows").children].map((r) => [r.querySelector("select").value, r.querySelector("input").checked]);
  $("rows").replaceChildren(...s.places.map((p, i) => {
    const row = el("div", "", { className: "row" }), a = el("label", s.places.length > 1 ? `Card ${i + 1}` : "Your card"), c = el("select"), b = el("label", "", { className: "flip" }), f = el("input", "", { type: "checkbox" });
    cards.forEach((n, k) => c.append(el("option", k < 22 ? `${k}. ${n}` : n, { value: k })));
    c.value = was[i] ? was[i][0] : i;
    f.checked = was[i] ? was[i][1] : false;
    a.append(c);
    b.append(f, document.createTextNode("Upside down"));
    row.append(a, b);
    return row;
  }));
}
$("spread").onchange = rows;
rows();
$("lay").onsubmit = (e) => {
  e.preventDefault();
  const took = [...$("rows").children].map((r) => [+r.querySelector("select").value, +r.querySelector("input").checked]);
  if (new Set(took.map((c) => c[0])).size < took.length) return say("The same card is there twice. A pack has only one of each."), $("notice").scrollIntoView({ block: "center" });
  open({ id: null, cards: link(+$("spread").value, took), asked: "" });
};

// ---------------------------------------------------------------- the archive
$("export").onclick = () => {
  const a = el("a", "", { download: `arcanon-readings-${new Date().toISOString().slice(0, 10)}.json` });
  a.href = URL.createObjectURL(new Blob([shelf.pack(KEY, stock(), (r) => tell(r.cards))], { type: "application/json" }));
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
};
$("import").onclick = () => $("file").click();
$("file").onchange = async () => {
  const f = $("file").files[0];
  $("file").value = "";
  if (!f) return;
  try {
    const n = shelf.merge(box, KEY, await f.text(), valid);
    stock();
    say(`${n.added} added` + (n.had ? `, ${n.had} already here` : "") + (n.bad ? `, ${n.bad} could not be read` : "") + ".");
  } catch { say("That file is not an archive from this page, or the browser will not store it. Nothing was changed."); }
};
addEventListener("hashchange", fromLink);
addEventListener("popstate", fromLink);
fromLink();
stock();

$("copy").addEventListener("click", () => {
  const link = location.origin + location.pathname + new URL($("big").href).hash;
  const say = (t) => { $("copied").textContent = t; };
  if (!navigator.clipboard) return say("Copy the address at the top of the browser.");
  navigator.clipboard.writeText(link).then(() => say("Copied."), () => say("Copy the address at the top of the browser."));
});
