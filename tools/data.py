"""Everything the cartridge reads: the cards, the table's picture and the words.

    python3 tools/data.py OUTDIR
"""
import os, sys

import cards, qr, readings as R
from font import cells

# The table's own lines. Four spreads come first, then these, then a line for each of the ten places.
TABLE = {"SAY_HOLD": "HOLD FIRE TO SHUFFLE", "SAY_THINK": "THINK OF YOUR QUESTION", "SAY_ASK": "ASK A YES OR NO QUESTION",
         "SAY_LET": "LET GO WHEN READY", "SAY_TURN": "FIRE: TURN IT OVER"}
LIST = ["SEND TO MY PHONE", "SHUFFLE AGAIN"]

# The table: 96 dots by 80 rows.
PLACES = 6                              # cards face down, two columns of 8 dots each
TOP, HIGH, HOP = 24, 36, 6              # a card's first row, its height, and how far it rises
LETTERS = {                             # 13 by 12, NUMERON's and ASTRON's
    "A": "....#####.... ...#######... ..###...###.. .###.....###. ###.......### ###.......### ############# ############# ###.......### ###.......### ###.......### ###.......###",
    "R": "###########.. ############. ###.......### ###.......### ###.......### ############. ###########.. ###...###.... ###....###... ###.....###.. ###......###. ###.......###",
    "C": "..#########.. .###########. ###.......### ###.......... ###.......... ###.......... ###.......... ###.......... ###.......... ###.......### .###########. ..#########..",
    "O": "..#########.. .###########. ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### .###########. ..#########..",
    "N": "###.......### ####......### #####.....### ######....### ###.###...### ###..###..### ###...###.### ###....###### ###.....##### ###......#### ###.......### ###.......###",
}
NAME, NAME_ROW = "ARCANON", 5


def small_back():
    """A card's back on the table: 14 dots by 36 rows, and a gap."""
    g = [[0] * 16 for _ in range(HIGH)]
    for y in range(HIGH):
        for x in range(14):
            dx, dy = abs(x - 6.5), abs(y - 17.5)
            edge = min(x, 13 - x, y, HIGH - 1 - y)
            corner = min(x, 13 - x) + min(y, HIGH - 1 - y) == 0
            g[y][x + 1] = int((edge == 0 and not corner) or (edge > 1 and (int(dx + dy) % 5 in (0, 1))))
    return g


def table():
    g = [[0] * 96 for _ in range(80)]
    for i, ch in enumerate(NAME):                               # 7 letters of 12 and a gap: each loses a dot from its middle
        for y, row in enumerate(LETTERS[ch].split()):
            for x, v in enumerate(row[:6] + row[7:]):
                g[NAME_ROW + y][3 + i * 13 + x] = int(v == "#")
    b = small_back()
    for n in range(PLACES):
        for y in range(HIGH):
            g[TOP + y][n * 16:n * 16 + 16] = b[y]
    return g


def column(g, n):
    """Column n of a picture, bottom row first, as the kernel counts."""
    return [sum(int(v) << (7 - i) for i, v in enumerate(row[n * 8:n * 8 + 8])) for row in reversed(g)]


def card_block(c):
    """A card as 512 bytes: columns 0-3 on a page, then 4, 5, the inks and the papers on the next. Bottom row first."""
    cols = [[sum(int(c.im.getpixel((n * 8 + i, y)) > 0) << (7 - i) for i in range(8)) for y in reversed(range(cards.H))] for n in range(6)]
    cols += [list(reversed(c.ink)), list(reversed(c.paper))]
    out = []
    for page in (cols[:4], cols[4:]):
        out += sum(page, []) + [0] * 8
    assert len(out) == 512
    return out


def say(text):
    s = cells(text)
    assert len(s) <= 24, f"{text!r} is {len(s)} cells"
    s = s.center(24)
    return "        .byte " + ",".join(f"${ord(c):02X}" for c in s) + f"   ; {text}\n"


def bytes_(vals):
    return "".join("        .byte " + ",".join(f"${v:02X}" for v in vals[i:i + 16]) + "\n" for i in range(0, len(vals), 16))


def main(out):
    head = "; made by tools/data.py. Do not edit.\n"
    deck = [f() for f in cards.DECK]
    said = R.readings()
    assert [c.name for c in deck] == list(said) and len(deck) == 22
    with open(os.path.join(out, "cards.inc"), "w") as f:
        f.write(head)
        for n, c in enumerate(deck + [cards.back()]):
            if n % 4 == 0:
                f.write(f"        org (SL_DECK+{n // 4}) * $800\n        rorg $F000\n")
            f.write(f"; {c.name}\n" + bytes_(card_block(c)))
    with open(os.path.join(out, "readings.inc"), "w") as f:         # by kind, then card, then way up
        f.write(head)
        for n in range(4 * 44):
            kind, card, flip = n // 44, n % 44 // 2, n % 2
            if n % 42 == 0:
                f.write(f"        org (SL_READ+{n // 42}) * $800\n        rorg $F000\n")
            f.write("".join(say(t) for t in said[deck[card].name][flip][kind]))
        f.write("Names\n" + "".join(say(c.name) for c in deck))
        f.write("PlaceNames\n" + "".join(say(t) for p in R.PLACE for t in R.PLACES[p][1:]))
    with open(os.path.join(out, "spreads.inc"), "w") as f:
        f.write(head)
        f.write("SpreadAt\n" + "".join(bytes_([R.PLACE.index(p) for p in (places + places[:1] * 5)[:5]]) for _, places in R.SPREADS))
        f.write("SpreadN\n" + bytes_([len(places) for _, places in R.SPREADS]))
    with open(os.path.join(out, "kinds.inc"), "w") as f:
        f.write(head + "KindOf\n" + bytes_([44 * R.KIND[p][flip] for p in R.PLACE for flip in (0, 1)]))
    with open(os.path.join(out, "list_words.inc"), "w") as f:
        f.write(head + "ListSay\n" + "".join(say(t) for v in R.VERDICT for t in v) + "".join(say(t) for t in LIST))
    qr.tables(out)
    g = table()
    with open(os.path.join(out, "table_pic.inc"), "w") as f:
        f.write(head + "TabPic\n")
        for n in range(12):
            f.write(bytes_(column(g, n)))
        b = [[0] * 16 for _ in range(HOP)] + small_back() + [[0] * 16 for _ in range(HOP)]
        f.write("BackL\n" + bytes_(column(b, 0)) + "BackR\n" + bytes_(column(b, 1)))
    lines = [s for s, _ in R.SPREADS] + list(TABLE.values()) + [R.PLACES[p][0] for p in R.PLACE]
    with open(os.path.join(out, "table_words.inc"), "w") as f:
        f.write(head + "".join(f"{name} = {4 + n}\n" for n, name in enumerate(TABLE)))
        f.write(f"SAY_PICK = {4 + len(TABLE)}\nSAYS = {len(lines)}\nTabSay\n" + "".join(say(t) for t in lines))


if __name__ == "__main__":
    main(sys.argv[1])
