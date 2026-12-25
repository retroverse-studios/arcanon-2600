"""Everything the cartridge reads: the cards, the table's picture and the words.

    python3 tools/data.py OUTDIR
"""
import os, sys

import cards
from font import cells

# What a card says: its name, then a line for each way up. 24 cells to a line.
SAYS = {
    "THE FOOL": ("LEAP, BUT LOOK FIRST", "TIE YOUR SHOELACES"),
    "THE MOON": ("IT LOOKS ODD IN THE DARK", "THE FOG IS CLEARING"),
    "DEATH": ("ONE DOOR SHUTS. GOOD.", "LET GO OF THE OLD THING"),
}
TABLE = [("HOLD FIRE TO SHUFFLE", "THREE CARDS SO FAR"), ("SHUFFLING...", "LET GO TO STOP"),
         ("LEFT AND RIGHT: CHOOSE", "FIRE: TURN IT OVER")]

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
    with open(os.path.join(out, "cards.inc"), "w") as f:
        f.write(head)
        for c in deck + [cards.back()]:
            f.write(f"; {c.name}\n" + bytes_(card_block(c)))
    g = table()
    with open(os.path.join(out, "table_pic.inc"), "w") as f:
        f.write(head + "TabPic\n")
        for n in range(12):
            f.write(bytes_(column(g, n)))
        b = [[0] * 16 for _ in range(HOP)] + small_back() + [[0] * 16 for _ in range(HOP)]
        f.write("BackL\n" + bytes_(column(b, 0)) + "BackR\n" + bytes_(column(b, 1)))
    with open(os.path.join(out, "table_words.inc"), "w") as f:
        f.write(head + "TabSay\n" + "".join(say(t) for pair in TABLE for t in pair))
    with open(os.path.join(out, "card_words.inc"), "w") as f:
        f.write(head + "CardSay\n")
        for c in deck:
            up, down = SAYS[c.name]
            f.write(say(c.name) + say(up) + say(c.name + " UPSIDE DOWN") + say(down))


if __name__ == "__main__":
    main(sys.argv[1])
