// A reading from its 16 digits: the spread from 1, then three digits for each of
// five cards. A card is its number times 2, and 1 more if it is upside down. The
// cartridge's QR code carries the same digits (src/qr.inc, tools/qr.py).
import D from "./data.js";

export const spreads = D.spreads, cards = D.cards;

// { spread, cards: [[number, upside down]] }, or null if no cartridge could have dealt it
export function parse(t) {
  if (typeof t !== "string" || !/^[1-9]\d{15}$/.test(t)) return null;
  const spread = +t[0] - 1, s = D.spreads[spread], all = t.slice(1).match(/\d{3}/g).map(Number);
  if (!s) return null;
  const n = s.places.length, took = all.slice(0, n);
  if (all.slice(n).some(Boolean) || took.some((c) => c >> 1 >= D.cards.length) || new Set(took.map((c) => c >> 1)).size < n) return null;
  return { spread, cards: took.map((c) => [c >> 1, c & 1]) };
}
export const link = (spread, took) => String(spread + 1) + [0, 1, 2, 3, 4].map((i) => String(took[i] ? took[i][0] * 2 + took[i][1] : 0).padStart(3, "0")).join("");

// What it says: { spread, parts: [{ place, card, number, down, words }], answer }
export function tell(t) {
  const r = parse(t), s = D.spreads[r.spread];
  const parts = r.cards.map(([number, down], i) => {
    const [place, kind] = D.places[s.places[i]][down];
    return { place, card: D.cards[number], number, down: !!down, words: D.words[number][down][kind] };
  });
  return { spread: s.name, parts, answer: r.spread === 3 ? D.verdicts[parts.filter((p) => !p.down).length] : "" };
}
