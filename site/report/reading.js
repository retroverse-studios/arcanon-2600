// A reading from its 16 digits: the spread from 1, then three digits for each of
// five cards. A card is its number times 2, and 1 more if it is upside down. The
// cartridge's QR code carries the same digits (src/qr.inc, tools/qr.py). The
// first card has 200 more for the warm reader, and 400 for the mysterious one.
import D from "./data.js";

export const spreads = D.spreads, order = D.order, cards = D.cards, voices = D.reader.voices.map((v) => v.name);

// { spread, voice, cards: [[number, upside down]] }, or null if no cartridge could have dealt it
export function parse(t) {
  if (typeof t !== "string" || !/^[1-9]\d{15}$/.test(t)) return null;
  const spread = +t[0] - 1, s = D.spreads[spread], all = t.slice(1).match(/\d{3}/g).map(Number);
  if (!s) return null;
  const voice = Math.floor(all[0] / 200);
  all[0] %= 200;
  if (voice >= voices.length) return null;
  const n = s.places.length, took = all.slice(0, n);
  if (all.slice(n).some(Boolean) || took.some((c) => c >> 1 >= D.cards.length) || new Set(took.map((c) => c >> 1)).size < n) return null;
  return { spread, voice, cards: took.map((c) => [c >> 1, c & 1]) };
}
export const link = (spread, took, voice = 0) => String(spread + 1) + [0, 1, 2, 3, 4].map((i) => String((took[i] ? took[i][0] * 2 + took[i][1] : 0) + (i ? 0 : 200 * voice)).padStart(3, "0")).join("");

// The reader's last words, by the rules of tools/reader.py: { hello, first, second, adds, number, card, words }
function sumsUp(all, voice) {               // all: [[number, upside down]]
  const n = all.length, R = D.reader.voices[voice], most = (counts) => counts.findIndex((v) => 2 * v > n), suit = [0, 0, 0, 0, 0], part = [0, 0, 0], seen = new Set();
  let total = 0, key = 0, down = 0, faces = 0, twice = -1;
  for (const [c, d] of all) {
    key += 2 * c + d;
    down += d;
    if (c < 22) { suit[0]++; part[c < 8 ? 0 : c < 15 ? 1 : 2]++; total += c; continue; }
    const rank = (c - 22) % 14;
    suit[1 + Math.floor((c - 22) / 14)]++;
    total += rank + 1;
    if (rank > 9) faces++;
    else if (seen.has(rank)) twice = rank;
    seen.add(rank);
  }
  while (total > 22) total = Math.floor(total / 10) + total % 10;
  const card = total % 22, a = suit[0] === n ? [6, 7, 8][most(part)] ?? 9 : [0, 1, 2, 3, 4][most(suit)] ?? 5;
  const b = !down ? 0 : down === n ? 1 : faces > 1 ? 4 : twice >= 0 ? -1 : 2 * down > n ? 2 : 3;
  return { hello: R.hello[(key >> 4) % 4], first: R.first[4 * a + key % 4], second: R.second[b < 0 ? 20 + twice : 4 * b + (key >> 2) % 4],
    adds: R.adds, number: card, card: D.cards[card], words: D.words[card][0][0] };
}

// What it says: { spread, parts: [{ place, card, number, down, words }], answer, reader }. No reader for one card, or a yes or no.
export function tell(t) {
  const r = parse(t), s = D.spreads[r.spread];
  const parts = r.cards.map(([number, down], i) => {
    const [place, kind] = D.places[s.places[i]][down];
    return { place, card: D.cards[number], number, down: !!down, words: D.words[number][down][kind] };
  });
  return { spread: s.name, parts, answer: r.spread === 3 ? D.verdicts[parts.filter((p) => !p.down).length] : "", reader: D.reader.for.includes(r.spread) ? sumsUp(r.cards, r.voice) : null };
}
