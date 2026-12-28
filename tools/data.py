"""Everything the cartridge reads: the cards, the table's picture and the words.

    python3 tools/data.py OUTDIR
"""
import os, sys

import cards, pack, qr, reader, readings as R, title
from font import cells
from ink import ink

# The table's own lines. The spreads come first, then these, then a line for each place.
TABLE = {"SAY_HOLD": "HOLD FIRE TO SHUFFLE", "SAY_THINK": "THINK OF YOUR QUESTION", "SAY_ASK": "ASK A YES OR NO QUESTION",
         "SAY_LET": "LET GO WHEN READY", "SAY_TURN": "FIRE: TURN IT OVER",
         "SAY_PACK": "22 CARDS. UP: ALL 78", "SAY_ALL": "78 CARDS. DOWN: JUST 22"}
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


def name():
    """The name, at the top of the table and the title."""
    g = [[0] * 96 for _ in range(80)]
    for i, ch in enumerate(NAME):                               # 7 letters of 12 and a gap: each loses a dot from its middle
        for y, row in enumerate(LETTERS[ch].split()):
            for x, v in enumerate(row[:6] + row[7:]):
                g[NAME_ROW + y][3 + i * 13 + x] = int(v == "#")
    return g


def table():
    g, b = name(), small_back()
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
    deck = [f() for f in pack.DECK]
    said = R.readings()
    assert [c.name for c in deck] == list(said) and len(deck) == 78
    with open(os.path.join(out, "cards.inc"), "w") as f:
        f.write(head)
        for n, c in enumerate(deck + [cards.back()]):
            if n % 4 == 0:
                f.write(f"        org (SL_DECK+{n // 4}) * $800\n        rorg $F000\n")
            f.write(f"; {c.name}\n" + bytes_(card_block(c)))
    def sayings(f, slice_, kinds):                              # by kind, then card, then way up: 39 to a slice, so a kind is four slices
        f.write(head)
        for n in range(len(kinds) * 156):
            if n % 39 == 0:
                f.write(f"        org ({slice_}+{n // 39}) * $800\n        rorg $F000\n")
            f.write("".join(say(t) for t in said[deck[n % 156 // 2].name][n % 2][kinds[n // 156]]))
    with open(os.path.join(out, "readings.inc"), "w") as f:
        sayings(f, "SL_READ", (R.IS, R.SNAG, R.HELP, R.TRY))
        f.write("        org SL_NAMES * $800\n        rorg $F000\nNames\n" + "".join(say(c.name) for c in deck))
    with open(os.path.join(out, "past.inc"), "w") as f:
        sayings(f, "SL_PAST", (R.WAS,))
    with open(os.path.join(out, "places.inc"), "w") as f:
        f.write(head + "PlaceNames\n" + "".join(say(t) for p in R.PLACE for t in R.PLACES[p][1:]))
    with open(os.path.join(out, "spreads.inc"), "w") as f:
        f.write(head)
        n = [len(places) for _, places in R.SPREADS]
        f.write("SpreadGo\n" + bytes_([sum(n[:i]) for i in range(len(n))]))
        f.write("SpreadAt\n" + "".join(bytes_([R.PLACE.index(p) for p in places]) for _, places in R.SPREADS))
        f.write("SpreadN\n" + bytes_(n))
    turn = lambda way: bytes_([R.ORDER[(R.ORDER.index(s) + way) % len(R.ORDER)] for s in range(len(R.ORDER))])
    with open(os.path.join(out, "order.inc"), "w") as f:
        f.write(head + "SpNext\n" + turn(1) + "SpPrev\n" + turn(-1))
    with open(os.path.join(out, "reader_words.inc"), "w") as f:     # two slices of lines for each reader
        flat = lambda ps: "".join(say(t) for p in ps for t in p)
        f.write(head + f"READERS = {len(reader.SAYS)}\n")
        for n, v in enumerate(reader.SAYS):
            f.write(f"        org (SL_TELL+{2 * n}) * $800\n        rorg $F000\n" + flat(v["first"]))
            f.write(f"        org (SL_TELL+{2 * n + 1}) * $800\n        rorg $F000\n" + flat(v["second"]) + "".join(say(t) for t in v["hello"] + [v["adds"], reader.ASK, reader.AGAIN]))
    with open(os.path.join(out, "kinds.inc"), "w") as f:
        f.write(head + "KindOf\n" + "".join(f"        .byte {'SL_PAST-SL_READ' if R.KIND[p][flip] == R.WAS else 4 * R.KIND[p][flip]}\n" for p in R.PLACE for flip in (0, 1)))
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
    shown = [title.scene(name(), eyes=e, tail=0) for e in range(len(title.EYES))]
    tails = [title.scene(name(), tail=t) for t in (0, 1)]
    cut = lambda g, col, row, rows: column(g, col)[79 - (row + rows - 1):79 - row + 1]
    for n, g in enumerate(shown + tails):                       # what moves is all inside the rows that are copied
        for y in range(80):
            for x in range(96):
                if g[y][x] != shown[0][y][x]:
                    assert (n < 4 and title.EYE_ROW <= y < title.EYE_ROW + title.EYE_ROWS and x // 8 - title.EYE_COL in (0, 1)
                            or n >= 4 and title.TAIL_ROW <= y < title.TAIL_ROW + title.TAIL_ROWS and x // 8 == title.TAIL_COL), (n, x, y)
    with open(os.path.join(out, "title_pic.inc"), "w") as f:
        f.write(head)
        for k, v in dict(EYE_COL=title.EYE_COL, EYE_ROWS=title.EYE_ROWS, EYE_LOW=80 - title.EYE_ROW - title.EYE_ROWS, TAIL_COL=title.TAIL_COL,
                         TAIL_ROWS=title.TAIL_ROWS, TAIL_LOW=80 - title.TAIL_ROW - title.TAIL_ROWS, SAYS=len(title.SAY), LOOKS=len(title.LOOKS)).items():
            f.write(f"TI_{k} = {v}\n")
        f.write("TiHue\n" + bytes_(title.HUE) + "TiLook\n" + bytes_([e for e, _ in title.LOOKS]) + "TiLong\n" + bytes_([n for _, n in title.LOOKS]))
        f.write("TiPic\n" + "".join(bytes_(column(shown[0], n)) for n in range(12)))
        f.write("TiEyes\n" + "".join(bytes_(cut(g, title.EYE_COL + c, title.EYE_ROW, title.EYE_ROWS)) for g in shown for c in (0, 1)))
        f.write("TiTails\n" + "".join(bytes_(cut(g, title.TAIL_COL, title.TAIL_ROW, title.TAIL_ROWS)) for g in tails))
        f.write("TiInk\n" + bytes_([ink(t) for t in title.SAY + [title.FIRE] + title.READERS]))
        f.write("TiWords\n" + "".join(say(t) for t in title.SAY + [title.FIRE] + title.READERS))
    lines = [s for s, _ in R.SPREADS] + list(TABLE.values()) + [R.PLACES[p][0] for p in R.PLACE]
    with open(os.path.join(out, "table_words.inc"), "w") as f:
        f.write(head + "".join(f"{name} = {len(R.SPREADS) + n}\n" for n, name in enumerate(TABLE)))
        f.write(f"SAY_PICK = {len(R.SPREADS) + len(TABLE)}\nSAYS = {len(lines)}\nTabInk\n" + bytes_([ink(t) for t in lines]) + "TabSay\n" + "".join(say(t) for t in lines))


if __name__ == "__main__":
    main(sys.argv[1])
