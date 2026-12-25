"""ARCANON's cards, drawn as shapes.

    python3 tools/cards.py OUT.png [SCALE]      the cards, side by side, as a television shows them

A card is 48 dots by 62 rows. Every row has two colours of its own: the ink,
for the dots that are lit, and the paper, for the rest. A dot is a little
narrower than a row is high, so a circle is drawn 1.17 times as wide as high.
All of it is our own drawing. The scenes are the old ones.
"""
import math, sys

from PIL import Image, ImageDraw

W, H = 48, 62
ASPECT = 1.17                           # dots across for each row down, for a round circle


class Card:
    def __init__(self, name):
        self.name = name
        self.im = Image.new("1", (W, H), 0)
        self.d = ImageDraw.Draw(self.im)
        self.ink, self.paper = [0x0E] * H, [0x00] * H

    def poly(self, *pts, on=1):
        self.d.polygon(pts, fill=on)

    def line(self, *pts, on=1, w=1):
        self.d.line(pts, fill=on, width=w)

    def box(self, x0, y0, x1, y1, on=1):
        self.d.rectangle((x0, y0, x1, y1), fill=on)

    def disc(self, cx, cy, r, on=1, ring=0):
        for y in range(H):
            for x in range(W):
                k = math.hypot((x - cx) / ASPECT, y - cy)
                if k <= r and k > r - (ring or 99):
                    self.im.putpixel((x, y), on)

    def dots(self, x, y, art):
        """'#' lights a dot, '-' puts one out, '.' leaves it."""
        for j, row in enumerate(art.split()):
            for i, ch in enumerate(row):
                if ch in "#-" and 0 <= x + i < W and 0 <= y + j < H:
                    self.im.putpixel((x + i, y + j), int(ch == "#"))

    def inks(self, *bands):
        """(first row, colour), ... each colour down to the next."""
        self._bands(self.ink, bands)

    def papers(self, *bands):
        self._bands(self.paper, bands)

    @staticmethod
    def _bands(out, bands):
        for (a, c), (b, _) in zip(bands, list(bands[1:]) + [(H, 0)]):
            for y in range(a, b):
                out[y] = c


def moon():
    c = Card("THE MOON")
    c.papers((0, 0x90), (8, 0x92), (15, 0x82), (21, 0x74), (26, 0x66), (30, 0x58), (34, 0x4A), (38, 0x3A), (42, 0x2C),
             (46, 0xC2), (48, 0x92), (54, 0x90))
    c.inks((0, 0x1E), (27, 0x00), (46, 0x9A), (50, 0x4A), (58, 0x9A))
    c.disc(23.5, 13, 10.8)                                      # the moon, with a face in its crescent
    c.disc(32, 11, 9.2, on=0)
    c.poly((21, 8), (26, 13), (22, 15), on=1)                   # the nose
    c.dots(17, 10, "--- .--")
    c.dots(19, 18, "----. ..---")
    for x, y in ((4, 5), (43, 4), (8, 20), (39, 20), (45, 13), (3, 13)):
        c.dots(x, y, ".#. ### .#.")
    for x0 in (1, 38):                                          # two towers
        c.box(x0, 30, x0 + 8, 45)
        c.dots(x0 - 1, 27, "##.###.## ##.###.## ###########")
        c.dots(x0 + 3, 33, "--- --- ---")
    wolf = """
#.........#
#........##
.#..#.####.
.#...####..
..#######..
..#######..
..#######..
..##...##..
..#.....#..
..#.....#..
""".split()
    c.dots(12, 36, "\n".join(wolf))                             # a dog and a wolf, noses up
    c.dots(25, 36, "\n".join(r[::-1] for r in wolf))
    for y, a, b in ((47, 6, 19), (47, 27, 42), (49, 2, 10), (49, 36, 46), (59, 5, 17), (59, 30, 44), (61, 14, 34)):
        c.line((a, y), (b, y))
    c.dots(15, 50, "##............## #..#......#..# ##.#......#.## .###.####.###. ...########... ....######.... .#.######.#... ...#.##.#.....")
    return c


def fool():
    c = Card("THE FOOL")
    c.papers((0, 0x94), (6, 0x96), (12, 0x98), (19, 0x9A), (26, 0x9C), (33, 0x9E), (40, 0x2E), (47, 0xAA), (54, 0xA8))
    c.inks((0, 0x1E), (11, 0x3C), (19, 0x44), (33, 0x60), (45, 0xC6), (47, 0x22), (53, 0x20))
    c.disc(42, 5, 3.6)                                          # the sun, and its rays
    c.dots(35, 0, "#. .. .. .. .. #.")
    c.dots(1, 2, "...##.##.. ....###... ..######.. .########. ########## ##-####### ########## .########. ..######..")     # his bundle, on a stick
    c.line((9, 10), (19, 19), w=2)
    c.dots(17, 1, """
..##...........
...###.........
....###........
.....###.......
...#######.....
..##########...
.############..
.############..
###############
###############
""")                                                            # a hat with a feather
    c.dots(19, 11, """
###########.
#######-###.
###########.
#############
###########..
######----..
.#########..
...#####....
""")                                                            # his face, looking up and away
    c.dots(19, 19, """
..#######...
.##########.
#############
##############
#############.
############..
############..
.##########...
.##########...
.##########...
.##########...
############..
#############.
##############
""")                                                            # a tunic
    c.line((31, 21), (38, 16), w=3)                             # an arm out, for balance
    c.dots(38, 13, ".##. #### ####")
    c.line((20, 21), (15, 19), w=3)
    c.dots(21, 33, """
...########..
...#########.
...####.####.
..####...####
..####...####
..####....####
.####.....####
.####......####
.####.......###
.####.......####
######......######
#######.....#######
""")                                                            # one foot nearly over the edge
    c.dots(3, 35, """
#.........##..
#........####.
##.......#####
.#.....####...
.##########...
..#########...
..#########...
..##.....##...
.##......##...
.#........#...
""")                                                            # a small dog, who has noticed
    c.poly((0, 45), (36, 45), (35, 49), (31, 52), (33, 56), (28, 61), (0, 61))         # the edge
    for x, y in ((5, 50), (15, 53), (24, 50), (9, 58), (21, 57)):
        c.line((x, y), (x + 3, y), on=0)
    for x, y in ((39, 57), (43, 59)):
        c.dots(x, y, "..#.. .###. ##### #####")
    return c


def death():
    c = Card("DEATH")
    c.papers((0, 0x60), (9, 0x62), (18, 0x64), (27, 0x54), (33, 0x46), (42, 0x38), (47, 0x2C), (52, 0xC2), (57, 0xC0))
    c.inks((0, 0x0E), (31, 0x00), (52, 0x1E))
    c.d.line([(9, 30), (7, 20), (10, 10), (16, 4), (24, 0), (31, 4), (37, 10), (40, 20), (38, 30)], fill=1, width=2)   # the hood
    c.disc(23.5, 13.5, 7.8)                                     # the skull
    c.box(18, 19, 29, 26)
    c.disc(19.3, 13.5, 2.5, on=0)
    c.disc(27.7, 13.5, 2.5, on=0)
    c.dots(19, 13, "#")
    c.dots(28, 13, "#")
    c.dots(23, 17, "-- --")
    c.dots(16, 21, "..-..........-.. ...-........-... ....--------.... ...#-#-##-#-#...")
    c.poly((9, 31), (38, 31), (43, 40), (45, 51), (2, 51), (4, 40))                    # the robe
    c.dots(19, 34, """
...----...
.---##---.
--#----#--
--#-##-#--
--#----#--
.--####--.
...----...
....--....
.--.--....
..----.--.
....----..
....--....
....--....
....--....
""")                                                            # a rose, cut out of it: the sky shows through
    for x0, x1 in ((13, 9), (34, 38)):
        c.line((x0, 38), (x1, 51), on=0)
    for x, y in ((4, 54), (14, 57), (25, 54), (35, 58), (43, 55)):
        c.dots(x, y, "#.# .#. #.#")
    return c


def back():
    """The back of every card: the same upside down as the right way up."""
    c = Card("THE BACK")
    for y in range(H):
        for x in range(W):
            dx, dy = abs(x - 23.5), abs(y - 30.5)
            edge = min(23.5 - dx, 30.5 - dy)
            k = math.hypot(dx / ASPECT, dy)
            on = edge in (1, 3) if edge < 4 else (k < 3.4 or 6 < k < 7.6 or (k > 9.5 and int(dx + dy) % 6 in (0, 1)) )
            if 1 <= edge <= 3 and dx > 19 and dy > 26 and edge == 1 and 23.5 - dx == 30.5 - dy:
                on = 0
            c.im.putpixel((x, y), int(on))
    for y in range(H):
        k = min(y, H - 1 - y)
        c.ink[y] = (0x2C, 0x2C, 0x2A, 0x2A, 0x1A, 0x1C, 0x1E, 0x1E)[k // 4]
        c.paper[y] = (0x60, 0x60, 0x62, 0x62, 0x64, 0x64, 0x54, 0x54)[k // 4]
    return c


DECK = [fool, moon, death]


def show(cards, path, scale=3):
    from palette import rgb
    sx, sy, gap = 1.71 * scale, 2 * scale, 14 * scale
    out = Image.new("RGB", (int(len(cards) * (W * sx + gap) + gap), int(H * sy + 2 * gap)), "black")
    for n, c in enumerate(cards):
        im = Image.new("RGB", (W, H))
        for y in range(H):
            for x in range(W):
                im.putpixel((x, y), rgb(c.ink[y] if c.im.getpixel((x, y)) else c.paper[y]))
        out.paste(im.resize((int(W * sx), int(H * sy)), Image.NEAREST), (int(gap + n * (W * sx + gap)), gap))
    out.save(path)


if __name__ == "__main__":
    show([f() for f in DECK + [back]], sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3)
