"""The 56 minor cards, drawn as shapes, as tools/cards.py draws the 22.

    python3 tools/minors.py OUT.png [SUIT] [SCALE]      a look at them

Each suit has a sky of its own: warm for wands, sea blue for cups, cold violet
for swords and green for pentacles. The scenes follow the old ones, and the
readings in tools/minor_words.py talk about what is in them.
"""
import contextlib, math, sys

from PIL import Image, ImageDraw, ImageFilter

from cards import ASPECT, H, W, Card
from minor_words import RANKS, SUITS

DECK = []


class Minor(Card):
    @contextlib.contextmanager
    def front(self, gap=1):
        """What is drawn inside stands in front of the rest, with a gap round it."""
        base, base_d = self.im, self.d
        self.im = Image.new("1", (W, H), 0)
        self.d = ImageDraw.Draw(self.im)
        yield
        new = self.im
        wide = new.convert("L").filter(ImageFilter.MaxFilter(2 * gap + 1)).convert("1")
        self.im, self.d = base, base_d
        self.im.paste(0, (0, 0), wide)
        self.im.paste(1, (0, 0), new)

    def disc(self, cx, cy, r, on=1, ring=0):
        super().disc(cx, cy, r - .12, on, ring)                 # no lone dots at its edges

    # ------------------------------------------------------------ the suits
    def wand(self, x, y0, y1, w=3):
        self.box(x, y0, x + w - 1, y1)
        for k, y in enumerate(range(y0 + 4, y1 - 2, 6)):
            if k % 2:
                self.dots(x + w, y - 2, ".## ##.")
            else:
                self.dots(x - 3, y - 2, "##. .##")
            if w > 2:
                self.dots(x + 1, y + 2, "-")

    def rod(self, x0, y0, x1, y1, w=3):
        self.line((x0, y0), (x1, y1), w=w)
        n = math.hypot(x1 - x0, y1 - y0)
        px, py = -(y1 - y0) / n, (x1 - x0) / n
        for t, s in ((.25, 1), (.55, -1), (.82, 1)):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            self.line((round(x), round(y)), (round(x + px * s * 3.5), round(y + py * s * 3.5)))

    def cup(self, x, y, size="m"):
        self.dots(x, y, {"t": "##### ##### .###. ..#.. .###.",
                         "s": "####### ####### .#####. ..###.. ...#... .#####.",
                         "m": "########## ########## ########## .########. .########. ..######.. ....##.... ....##.... ..######.. .########.",
                         }[size])

    def big_cup(self, cx, y, r=11):
        self.poly((cx - r, y), (cx + r, y), (cx + r - 1, y + 8), (cx + 5, y + 14), (cx - 5, y + 14), (cx - r + 1, y + 8))
        self.box(cx - 2, y + 14, cx + 2, y + 20)
        self.box(cx - 4, y + 16, cx + 4, y + 17)
        self.poly((cx - 8, y + 24), (cx + 8, y + 24), (cx + 4, y + 20), (cx - 4, y + 20))
        self.line((cx - r + 2, y + 2), (cx + r - 2, y + 2), on=0)

    def sword(self, x, y0, y1, up=True, w=2):
        """A straight one. x is the blade's left edge."""
        n = y1 - y0
        rows = [(0, 1)] + [(0, w)] * (n - 7) + [(-3, w + 6)] * 2 + [(0, w)] * 3 + [(-1, w + 2)]
        for k in range(n):
            a, b = rows[k]
            y = y0 + k if up else y1 - k
            self.box(x + a, y, x + a + b - 1, y)

    def blade(self, x0, y0, x1, y1, w=2):
        """A slanted one, from its hilt to its point."""
        self.line((x0, y0), (x1, y1), w=w)
        n = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / n, (y1 - y0) / n
        x, y = x0 + ux * 6, y0 + uy * 6
        self.line((round(x - uy * 4.5), round(y + ux * 4)), (round(x + uy * 4.5), round(y - ux * 4)), w=2)

    def coin(self, cx, cy, r=5):
        self.disc(cx, cy, r)
        if r >= 9:
            self.disc(cx, cy, r - 1.5, on=0, ring=1.3)
            p = [(cx + math.sin(k * 4 * math.pi / 5) * (r - 3) * ASPECT, cy - math.cos(k * 4 * math.pi / 5) * (r - 3)) for k in range(6)]
            self.d.line(p, fill=0, width=1)
        elif r >= 5:
            self.dots(round(cx - 3), round(cy - 3), "...-... ..---.. ------- .-----. ..---.. .--.--.")
        else:
            self.dots(round(cx - 2), round(cy - 1), "..-.. ----- .-.-.")

    # ------------------------------------------------------------ people and places
    def person(self, cx, y, h, arms=(), wide=.24, legs=False, skirt=1.2):
        r = max(1.9, h * .115)
        self.disc(cx, y + r, r)
        top, half = round(y + 2 * r + .6), h * wide
        hem = y + h * .62 if legs else y + h
        self.poly((round(cx - half * .8), top), (round(cx + half * .8), top), (round(cx + half * (skirt if not legs else .9)), round(hem)),
                  (round(cx - half * (skirt if not legs else .9)), round(hem)))
        for x1, y1 in arms:
            s = 1 if x1 > cx else -1
            self.line((round(cx + s * half * .6), top + 1), (x1, y1), w=2 if h < 30 else 3)
        if legs:
            for s in (-1, 1):
                self.line((round(cx + s * half * .4), round(hem)), (round(cx + s * half * .8), round(y + h)), w=2 if h < 26 else 3)

    def cloud(self, cx, cy, k=1.0):
        for dx, dy, r in ((-8, 1, 3.4), (-3, -1, 4.4), (3, 0, 4), (8, 1.5, 3)):
            self.disc(cx + dx * k, cy + dy * k, r * k)

    def fist(self, x, y):
        """A hand from the right, round something at x."""
        self.dots(x, y, "..######...... .#########.... ############.. .############# ############## .############# ############.. ..########....")

    def stars(self, *at):
        for x, y in at:
            self.dots(x, y, ".#. ### .#.")

    def waves(self, y0, y1, k=0):
        for n, y in enumerate(range(y0, y1, 2)):
            for x in range((n * 7 + k) % 13 - 8, W, 13):
                self.line((x, y), (x + 6, y))

    def bricks(self, y0, y1):
        """A wall with its mortar cut out."""
        self.box(0, y0, W - 1, y1)
        for n, y in enumerate(range(y0 + 3, y1 + 1, 4)):
            self.line((0, y), (W - 1, y), on=0)
            for x in range(5 + n % 2 * 6, W, 12):
                self.line((x, y - 3), (x, y), on=0)

    def tufts(self, y, xs=(3, 14, 25, 35, 43)):
        for k, x in enumerate(xs):
            self.dots(x, y + k % 2 * 2, "#.# .#.")

    def horse(self, x, y, pose="walk", left=False):
        """Its nose, looking right, is near x+33. About 30 rows with its legs."""
        def p(*pts):
            return [((x + 33 - (a - x)) if left else a, b) for a, b in pts]
        cx = x + 14
        self.poly(*p((x + 4, y + 9), (x + 9, y + 7), (x + 20, y + 8), (x + 24, y + 10), (x + 23, y + 17), (x + 17, y + 18), (x + 8, y + 17), (x + 4, y + 16)))
        self.poly(*p((x + 18, y + 9), (x + 23, y + 1), (x + 27, y - 1), (x + 28, y + 5), (x + 24, y + 14)))            # the neck
        self.poly(*p((x + 23, y + 0), (x + 27, y - 1), (x + 33, y + 5), (x + 32, y + 8), (x + 27, y + 6)))
        self.line(*p((x + 24, y - 3), (x + 24, y + 0)))                                                               # an ear
        legs = {"walk": [((21, 15), (24, 20), (22, 26)), ((19, 16), (18, 22), (19, 28)), ((8, 15), (6, 21), (8, 28)), ((10, 16), (12, 22), (10, 28))],
                "stand": [((21, 15), (21, 28)), ((18, 16), (18, 28)), ((6, 15), (6, 28)), ((9, 16), (9, 28))],
                "gallop": [((21, 14), (29, 17), (32, 21)), ((20, 15), (27, 21), (27, 25)), ((6, 14), (0, 20), (-3, 26)), ((8, 16), (4, 23), (-1, 27))],
                "rear": [((21, 13), (28, 13), (28, 18)), ((21, 11), (29, 9), (31, 13)), ((7, 15), (5, 22), (7, 28)), ((9, 16), (10, 23), (12, 28))]}[pose]
        for leg in legs:
            self.d.line(p(*[(x + a, y + b) for a, b in leg]), fill=1, width=2)
        self.d.line(p((x + 4, y + 10), (x, y + 13), (x - 2, y + 20)), fill=1, width=2)                                # the tail
        eye = p((x + 28, y + 3))[0]
        self.im.putpixel(eye, 0) if 0 <= eye[0] < W else None

    def rider(self, cx, y, hand, helm=True):
        """Sitting on a horse whose back is about 17 rows below y."""
        self.disc(cx, y + 3, 3.2)
        if helm:
            self.dots(round(cx) - 3, y + 2, "....--- .......")
            self.dots(round(cx) - 4, y - 3, "..###.... .####.... ##.##....")
        self.poly((cx - 4, y + 7), (cx + 4, y + 7), (cx + 4, y + 17), (cx - 4, y + 17))
        self.line((cx + 2, y + 9), hand, w=2)
        self.line((cx + 1, y + 16), (cx + 5, y + 25), w=3)

    def ruler(self, crown, robe=26, beard=False, hair=2, wide=17, arms=((8, 40),), smile=True):
        """A king or a queen, from the front, on a throne. The face is in rows 13-24."""
        self.box(9, 6, 38, 45)                                          # the throne, its middle cut out
        self.box(11, 8, 36, 45, on=0)
        for x in (7, 36):
            self.dots(x, 2, ".##. #### #### .##.")
        with self.front():
            self.dots(15, 5, crown)
            self.box(17, 13, 30, 23)
            self.box(20, 24, 27, 26)
            if hair:
                for s in range(hair):
                    self.box(16 - s, 13 + s, 16 - s, 25 + s)
                    self.box(31 + s, 13 + s, 31 + s, 25 + s)
            self.poly((17, 26), (30, 26), (24 + wide, 46), (24 + wide, 54), (23 - wide, 54), (23 - wide, 46))
            self.face(19, 14)
            if beard:
                self.poly((17, 20), (30, 20), (29, 28), (23, 32), (18, 28))
                self.dots(20, 21, "--------")
            elif smile:
                self.dots(20, 21, "-......- .------.")
        for x, y in arms:
            s = 1 if x > 24 else -1
            self.line((24 + s * 7, 29), (24 + s * (wide - 2), 44), on=0)


CROWNS = {"king": """
#...#...##...#...#
##.###..##..###.##
##################
##################
##.##.##..##.##.##
##################
##################
""", "queen": """
........##........
...#...####...#...
...##.######.##...
...############...
...############...
...############...
.................
"""}


def card(ink, paper):
    def make(draw):
        def f():
            c = Minor(f.title)
            c.inks(*ink)
            c.papers(*paper)
            draw(c)
            return c
        n = len(DECK)
        f.title = f"{RANKS[n % 14]} OF {SUITS[n // 14]}"
        DECK.append(f)
        return f
    return make


# ================================================================ WANDS: warm skies and dry hills
WARM = (0, 0x3A), (8, 0x3C), (16, 0x2C), (24, 0x2E), (33, 0x1E)
SAND = (46, 0x2A), (54, 0x28)


@card([(0, 0xC4), (8, 0x22), (28, 0x32), (37, 0x22), (48, 0x20)], [(0, 0x9C), (12, 0x9E), (24, 0x2E), (36, 0x1E), (47, 0xCA), (54, 0xC8)])
def _(c):                                                               # a stick with new leaves
    c.box(21, 3, 26, 44)
    c.dots(12, 5, "####..... .######.. ..#######")
    c.dots(27, 2, "....##### ..######. #######..")
    c.dots(12, 16, "####..... .######.. ..#######")
    c.dots(27, 12, "....##### ..######. #######..")
    for x, y in ((23, 9), (22, 15), (24, 21), (23, 42)):
        c.dots(x, y, "-- -.")
    with c.front():
        c.fist(18, 28)
        c.cloud(41, 33, .9)
    c.poly((0, 50), (9, 46), (20, 51), (32, 47), (47, 52), (47, 53), (0, 53))
    c.tufts(56)


@card([(0, 0x32), (13, 0x24), (23, 0x40), (43, 0x34), (50, 0x32)], [*WARM, (40, 0x9A), (43, 0x2C), (54, 0x2A)])
def _(c):                                                               # the map, or the world, in one hand
    c.wand(3, 4, 44)
    c.wand(41, 4, 44)
    c.dots(11, 11, ".############. ##############")
    c.disc(17.5, 17.5, 4.4)
    c.box(12, 13, 23, 14)
    c.poly((11, 23), (24, 23), (29, 43), (7, 43))
    c.line((23, 25), (32, 23), w=3)
    with c.front():
        c.disc(33.5, 16, 5.6)
    c.dots(29, 12, "....--.... ..-----... .-----.-.. ...---..-. ....--.... .....---.. ......--.. ......-...")
    c.line((17, 27), (17, 43), on=0)
    c.bricks(44, 61)


@card([(0, 0x32), (20, 0x40), (38, 0x40), (50, 0x20)], [(0, 0x1E), (10, 0x2E), (20, 0x3E), (30, 0x4E), (37, 0x9A), (50, 0x2A), (56, 0x28)])
def _(c):                                                               # the ships are out
    c.wand(4, 6, 48)
    c.wand(35, 3, 52)
    c.wand(43, 8, 52)
    with c.front():
        c.person(19, 15, 35, arms=((34, 26),))
    c.poly((0, 50), (30, 50), (36, 54), (47, 53), (47, 61), (0, 61))
    for x, y in ((5, 54), (15, 57), (27, 55), (38, 58)):
        c.line((x, y), (x + 3, y), on=0)
    for x, y in ((9, 40), (28, 38)):
        c.dots(x - 1, y, "..#.. ..##. ..### ##### .###.")


@card([(0, 0x34), (4, 0xC4), (14, 0x34), (28, 0x24), (34, 0x42), (53, 0x34), (55, 0xC2)], [(0, 0x1C), (14, 0x1E), (30, 0x9E), (46, 0xDA), (54, 0xD8)])
def _(c):                                                               # bunting, and a reason for it
    for x in (3, 13, 32, 42):
        c.wand(x, 3, 50)
    with c.front():
        for x in range(2, 46):
            y = 6 + round(5 * math.sin((x - 2) / 43 * math.pi))
            c.box(x, y, x, y + 2)
        for x in range(4, 44, 6):
            y = 8 + round(5 * math.sin((x - 2) / 43 * math.pi))
            c.dots(x, y, "##### .###. ..#..")
    for x, a in ((20, 17), (28, 31)):
        c.person(x, 28, 24, arms=((a, 24), (24, 36)), wide=.13, skirt=1.3)
    c.tufts(56)


@card([(0, 0x34), (30, 0x32), (40, 0x42), (52, 0x40)], [(0, 0x9A), (12, 0x9C), (24, 0x9E), (36, 0x2E), (46, 0xD8), (55, 0xD6)])
def _(c):                                                               # five sticks, one tent
    for a in ((3, 34, 24, 3), (10, 5, 36, 33), (45, 30, 18, 6), (30, 2, 38, 36), (2, 16, 44, 12)):
        with c.front():
            c.rod(*a)
    with c.front():
        c.poly((24, 37), (44, 59), (3, 59))
    c.poly((24, 44), (30, 59), (18, 59), on=0)
    c.line((24, 37), (24, 34))


@card([(0, 0x34), (11, 0xC4), (16, 0x24), (22, 0x42), (32, 0x22), (56, 0xC2)], [(0, 0x1C), (10, 0x1E), (22, 0x9E), (34, 0x9C), (52, 0xCA), (57, 0xC8)])
def _(c):                                                               # the winner, a hat, and the horse
    for x in (2, 9, 34, 41):
        c.wand(x, 3, 30, 2)
    with c.front():
        c.horse(5, 30, "walk")
        c.rider(20, 14, (32, 20), helm=False)
        c.dots(15, 11, "..##..##.. ########## .########.")
        c.wand(31, 1, 28, 2)
    with c.front():
        c.disc(32, 4, 4.2, ring=1.6)
    c.box(16, 37, 26, 38, on=0)
    c.tufts(59)


@card([(0, 0x32), (16, 0x42), (38, 0x20), (44, 0x34)], [*WARM, (38, 0xDA), (44, 0x3A), (52, 0x38)])
def _(c):                                                               # one on the hill, and six who want it
    c.poly((9, 45), (14, 38), (32, 37), (39, 45), (39, 47), (9, 47))
    c.person(23, 8, 30, arms=((13, 21), (33, 13)), legs=True)
    with c.front():
        c.rod(7, 27, 42, 8)
    c.dots(12, 20, "### ### ###")
    c.dots(31, 12, "### ### ###")
    for x, y in ((1, 45), (9, 49), (17, 46), (27, 48), (36, 45), (43, 49)):
        with c.front():
            c.wand(x, y, 61)


@card([(0, 0x32), (49, 0xC2), (54, 0x9E)], [(0, 0x9E), (14, 0x9C), (28, 0x9A), (40, 0x2E), (47, 0xDA), (54, 0x94)])
def _(c):                                                               # eight at once, and fast
    for k in range(8):
        x, y = (1, 13 + k // 2 * 10) if k % 2 == 0 else (25, 9 + k // 2 * 10)
        c.line((x, y), (x + 20, y - 8), w=3)
        c.line((x + 6, y - 3), (x + 5, y - 6))
        c.line((x + 13, y - 5), (x + 15, y - 3))
    c.poly((0, 50), (12, 47), (24, 50), (38, 46), (47, 49), (47, 53), (0, 53))
    c.waves(55, 61)


@card([(0, 0x32), (12, 0x24), (23, 0x42), (40, 0x40), (50, 0x32)], [*WARM, (44, 0xDA), (54, 0xD8)])
def _(c):                                                               # tired, and still here
    for x in (1, 7, 13, 19, 27, 33, 39, 45):
        c.wand(x, 5 + x % 4, 47, 2)
    with c.front(2):
        c.person(22, 13, 41, arms=((36, 31),), wide=.2, legs=True)
        c.disc(22, 18, 5.2)
        c.dots(16, 13, "############# #############")
    c.line((17, 16), (28, 16), on=0)
    c.dots(20, 19, "--..-- ...... .----.")
    with c.front():
        c.wand(35, 10, 58)
        c.box(33, 29, 39, 32)


@card([(0, 0x32), (28, 0x24), (34, 0x42), (56, 0x20)], [*WARM, (44, 0x9A), (49, 0xDA), (56, 0xD8)])
def _(c):                                                               # all the sticks
    for k in range(10):
        c.line((20 - k * 2, 38 - k // 2), (47 - k * 4, 2 + abs(k - 3)), w=1 if k % 2 else 2)
    with c.front():
        for k in range(5):
            c.rod(3 + k * 3, 33 + k * 2, 17 + k * 7, 2 + k * 2, 2)
    with c.front(2):
        c.poly((20, 36), (31, 32), (36, 46), (24, 48))                  # bent under them
        c.disc(17.5, 36, 4.4)
        c.line((28, 34), (17, 30), w=3)
        c.line((26, 46), (21, 57), w=3)
        c.line((33, 45), (38, 57), w=3)
    c.box(18, 57, 23, 58)
    c.box(36, 57, 42, 58)


def page(c, item, hat):
    """A young one, standing, with the suit's sign held up."""
    c.person(20, 11, 47, wide=.17, arms=((33, 27), (9, 34)), legs=True)
    c.disc(20, 17, 5.4)
    c.dots(17, 16, "-....- ...... ...... .----.")
    c.dots(11, 6, hat)
    c.line((14, 38), (26, 38), on=0)
    c.box(13, 57, 18, 58)
    c.box(24, 57, 30, 58)
    with c.front():
        item()


CAP = "...............## .............###. ....########### ...##########... ..############.. .##############. ..--------------"


@card([(0, 0x34), (6, 0x42), (13, 0x24), (24, 0x42), (40, 0x32), (56, 0x20)], [*WARM, *SAND])
def _(c):
    page(c, lambda: c.wand(33, 3, 56), CAP)
    c.poly((4, 52), (9, 45), (13, 52))
    c.poly((38, 52), (43, 47), (47, 52))


@card([(0, 0x42), (5, 0x0A), (13, 0x42), (24, 0x22), (52, 0x20)], [*WARM, *SAND])
def _(c):                                                               # off at a gallop
    c.poly((0, 46), (6, 38), (13, 46))
    c.poly((36, 46), (43, 40), (47, 46))
    with c.front():
        c.horse(6, 26, "rear")
        c.rider(18, 10, (30, 14))
        c.wand(30, 1, 23, 2)
        c.poly((13, 17), (4, 22), (3, 28), (13, 25))                    # his cloak behind him
    for x, y in ((4, 56), (24, 58), (38, 56)):
        c.line((x, y), (x + 5, y))


@card([(0, 0x20), (6, 0x1E), (12, 0x32), (24, 0x40), (55, 0x20)], [*WARM, (40, 0x3C), (54, 0x2A)])
def _(c):                                                               # a sunflower, and the cat
    c.ruler(CROWNS["queen"], arms=((1, 1), (40, 1)))
    with c.front():
        c.wand(3, 6, 53)
    with c.front():
        c.disc(41, 29, 5)
        c.box(40, 34, 41, 46)
    c.disc(41, 29, 2, on=0)
    for k in range(10):
        a = k * math.pi / 5
        c.im.putpixel((max(0, min(47, round(41 + math.sin(a) * 7))), round(29 + math.cos(a) * 6)), 1)
    c.dots(17, 40, """
..-.....-......
..--...--......
..-------......
..-#---#-....-.
..-------....--
...-----......-
...------....--
..---------.--.
..----------...
..----------...
..----------...
..-----------..
..------------.
..--.----.----.
""")


@card([(0, 0x32), (5, 0x1E), (12, 0x24), (20, 0x32), (30, 0x42), (54, 0x20)], [*WARM, (44, 0x3A), (54, 0x28)])
def _(c):
    c.ruler(CROWNS["king"], beard=True, hair=0, arms=((1, 1), (40, 1)))
    with c.front():
        c.wand(41, 5, 56)
        c.box(39, 36, 45, 39)
    c.dots(20, 38, "..##.... .#..#..# .#...##. .##..... ..####.. ....###. ...###.. .###.... ".replace("#", "-"))      # a salamander
    c.dots(3, 57, "..##......... .#######...## ####.#######. .##...##.##..")


# ================================================================ CUPS: the sea, and pinks
SEA = (0, 0x9E), (10, 0x9C), (20, 0x9A), (30, 0xAA)
DEEP = (46, 0x94), (53, 0x92)


@card([(0, 0x0E), (12, 0x1C), (38, 0x3C), (48, 0x9E)], [(0, 0x5A), (9, 0x5C), (18, 0x4C), (28, 0x4E), (38, 0x9C), (47, 0x94), (55, 0x92)])
def _(c):                                                               # full, and running over
    c.dots(15, 0, "##.......##...... ###.....####..... .####..######.... ..##############. ...############.. ....#########.... .....#####....... ......###........")
    c.big_cup(23, 14, 12)
    for x, y0 in ((8, 16), (5, 20), (38, 16), (41, 20)):
        c.line((x, y0), (x, 45))
    with c.front():
        c.dots(14, 38, "..################.. .################### #################### .################## ...##############...")
    c.waves(49, 61)
    c.dots(6, 53, "..#.. #.#.# ##### .###.")
    c.dots(36, 55, "..#.. #.#.# ##### .###.")


@card([(0, 0x42), (15, 0x1C), (30, 0x24), (37, 0x52), (54, 0xC4)], [(0, 0x9C), (12, 0x9E), (24, 0x5E), (36, 0x4E), (47, 0xDA), (55, 0xD8)])
def _(c):                                                               # one toast
    c.dots(17, 1, "..###....###.. .#####..#####. ############## ############## ############## .############. ..##########.. ...########... ....######.... .....####..... ......##......")
    c.cup(13, 18)
    c.cup(25, 18)
    for s in (1, -1):
        x = (lambda v: v if s == 1 else 47 - v)
        c.disc(x(7), 32, 4.6)
        c.dots(x(12) if s == 1 else x(13), 32, "## ##")
        c.poly((x(2), 38), (x(12), 38), (x(14), 58), (x(0), 58))
        c.line((x(9), 40), (x(17), 29), w=3)
        c.im.putpixel((x(9), 31), 0)
    c.tufts(59, (17, 24, 30))


@card([(0, 0x1C), (9, 0x24), (22, 0x52), (34, 0x54), (46, 0x42), (54, 0x1E)], [(0, 0x9E), (14, 0x9C), (28, 0x9A), (44, 0xCA), (52, 0xC6)])
def _(c):                                                               # three friends, no agenda
    for x, a in ((9, 14), (24, 24), (38, 33)):
        c.cup(a - 5, 0)
        with c.front():
            c.person(x, 16, 36, arms=((a, 11), (x + (9 if x < 20 else -9), 30)), wide=.17, skirt=1.45)
        c.dots(x - 2, 19, "-..- .... .--.")
    for x, y in ((3, 55), (14, 57), (24, 55), (34, 58), (42, 55)):
        c.dots(x, y, ".#. ### .#. .#.")


@card([(0, 0xC4), (18, 0x2A), (31, 0x42), (45, 0x1C), (57, 0xC2)], [(0, 0x9E), (12, 0x9C), (26, 0x9A), (38, 0xDA), (54, 0xD8)])
def _(c):                                                               # bored, under a tree
    for x, y, r in ((7, 6, 7), (15, 5, 7), (23, 7, 6), (11, 11, 6), (2, 12, 5)):
        c.disc(x, y, r)
    c.box(6, 16, 11, 45)
    with c.front():
        c.disc(18, 26, 4.2)
        c.poly((12, 31), (23, 31), (25, 45), (10, 45))
        c.line((22, 44), (28, 38), (30, 45), w=3)
        c.line((13, 35), (24, 35), w=2)
    c.dots(17, 26, "--.--")
    c.line((13, 37), (22, 37), on=0)
    with c.front():
        c.cup(31, 18)
        c.cloud(44, 28, .8)
        c.box(32, 26, 42, 29)
    for x in (4, 17, 30):
        c.cup(x, 47)
    c.tufts(59, (13, 26, 41))


@card([(0, 0x00), (42, 0x04), (47, 0x1C), (57, 0x42)], [(0, 0x08), (10, 0x0A), (20, 0x0C), (32, 0x9A), (38, 0xAA), (43, 0xD8), (54, 0xD6)])
def _(c):                                                               # three spilt, two standing
    c.poly((24, 4), (29, 8), (30, 16), (36, 24), (37, 46), (12, 46), (13, 24), (18, 16), (19, 8))
    c.disc(24, 9, 5)
    c.line((24, 20), (22, 46), on=0)
    for x0 in (38, 42, 46):
        c.box(x0, 32, x0, 37)
    c.line((36, 31), (47, 31))
    c.box(1, 22, 8, 34)
    c.dots(1, 19, "##.##.## ########")
    c.box(4, 30, 5, 34, on=0)
    for x, y in ((1, 48), (12, 51), (22, 48)):                          # on their sides
        c.dots(x, y, "####....# #######.# ######### #######.# ####....#")
    c.cup(33, 47, "s")
    c.cup(41, 47, "s")
    for x, y in ((3, 57), (14, 59), (25, 57)):
        c.line((x, y), (x + 6, y))


@card([(0, 0x42), (6, 0x0E), (35, 0x1C), (44, 0x0E), (51, 0x1C)],
      [(0, 0x9E), (12, 0x9C), (20, 0x9A), (28, 0xCA), (40, 0xC8), (50, 0xC6)])
def _(c):                                                               # flowers in every one
    c.poly((14, 0), (33, 0), (38, 5), (9, 5))
    c.box(12, 6, 35, 24)
    c.box(20, 14, 27, 24, on=0)
    for x in (14, 30):
        c.box(x, 9, x + 3, 12, on=0)
    for y, xs in ((29, (2, 19, 36)), (45, (2, 19, 36))):
        for x in xs:
            with c.front():
                c.dots(x, y, "...#..#... .########. ..##--##.. .########. ....##.... .##.##.##. ..######.. ########## ########## .########. ..######.. ....##.... ..######.. .########.")


@card([(0, 0x1E), (10, 0x1C), (17, 0x0E), (20, 0x4E), (30, 0x1C), (38, 0x0E), (47, 0x1C)], [(0, 0x70), (10, 0x72), (20, 0x64), (30, 0x66), (40, 0x56), (50, 0x58)])
def _(c):                                                               # and one has a dragon in it
    icons = ["...#... ..###.. #.###.# ####### .#####.",                                             # a crown of a kind
             ".#.#.#. .#####. .#-#-#. .#####. .#####.",                                             # a castle
             "..###.. .#..... ..###.. .....#. .####..",                                             # a snake
             "...#... ..###.. .#####. ..###.. ...#...",                                             # a jewel
             "#..##.. ##.##.# .###### ..####. .##.##.",                                             # the dragon
             ".##.##. ####### .#####. ..###.. ...#...",                                             # a heart
             "..###.. .#-#-#. .#####. ..###.. ..#.#.."]                                             # a face
    for k, (x, y) in enumerate(((4, 3), (20, 1), (36, 3), (12, 21), (28, 21), (4, 41), (36, 41))):
        c.dots(x, y, icons[k])
        c.cup(x, y + 7, "s")
        c.dots(x - 2, y + 13, ".#########. ###########")
    c.person(23, 42, 19, arms=((14, 40), (33, 40)))


@card([(0, 0x1E), (13, 0x42), (32, 0x20), (39, 0x1C)], [(0, 0x90), (10, 0x92), (20, 0x94), (31, 0x84), (38, 0x96), (46, 0xC4), (55, 0xC2)])
def _(c):                                                               # stacked neatly, and off
    c.disc(11, 7, 6.5)
    c.disc(14, 6, 5.2, on=0)
    c.poly((14, 38), (22, 32), (34, 30), (47, 27), (47, 38))
    with c.front():
        c.person(33, 13, 20, arms=((40, 22),), legs=True)
    c.line((41, 16), (41, 31))
    for k in range(3):
        c.cup(7 + k * 13, 40, "s")
    for k in range(5):
        c.cup(1 + k * 10, 51, "s")
    c.line((0, 47), (47, 47))
    c.line((0, 58), (47, 58))


@card([(0, 0x1C), (17, 0x42), (22, 0x24), (32, 0x52), (48, 0x22)], [(0, 0x82), (10, 0x84), (20, 0x9A), (32, 0x9C), (48, 0x1C), (55, 0x1A)])
def _(c):                                                               # a full shelf
    for k in range(9):
        a = (k - 4) / 4
        c.cup(round(21 + a * 20), round(1 + 10 * a * a), "t" if k % 2 else "t")
    c.line((9, 8), (38, 8))
    c.dots(16, 16, "...########... .############. ############## ##############")
    c.box(18, 20, 29, 30)
    c.dots(19, 23, "--......-- .-......-. .......... .......... .-......-. ..------..")
    c.poly((15, 32), (32, 32), (40, 49), (7, 49))
    c.poly((11, 38), (36, 36), (36, 39), (11, 42), on=0)                # his arms, folded
    c.poly((13, 39), (34, 37), (34, 38), (13, 41))
    c.box(4, 50, 43, 53)
    for x in (6, 38):
        c.box(x, 54, x + 3, 61)
    c.box(14, 54, 20, 60)
    c.box(27, 54, 33, 60)


@card([(0, 0x44), (4, 0x3C), (8, 0x1E), (14, 0x1C), (24, 0x26), (35, 0x42), (55, 0x1E)],
      [(0, 0x94), (12, 0x96), (24, 0x98), (36, 0x9C), (46, 0xC8), (54, 0xC4)])
def _(c):                                                               # a rainbow, and everyone in the garden
    c.disc(23.5, 33, 32.5, ring=3)
    for k in range(10):
        a = (k - 4.5) / 4.5 * 1.2
        c.cup(round(21.5 + math.sin(a) * 21.5), round(28 - math.cos(a) * 21), "t")
    c.box(0, 27, 47, 61, on=0)
    for x, a in ((16, 9), (31, 38)):
        c.person(x, 28, 28, arms=((a, 25), (24, 41)), wide=.14, skirt=1.4)
    for x, a in ((4, 9), (43, 38)):
        c.person(x, 41, 15, arms=((a, 43),), wide=.17)
    c.tufts(57)


@card([(0, 0x52), (5, 0x42), (13, 0x2E), (24, 0x52), (40, 0x84), (56, 0x20)], [*SEA, (40, 0x9A), (46, 0x94), (53, 0x1C)])
def _(c):                                                               # a fish in the cup, and it is chatty
    def item():
        c.cup(31, 14)
        c.dots(30, 5, "..####..... .######.... ##-#####..# ########.## .########## ########.## .#####....# ..####.....")
    page(c, item, CAP)
    c.waves(47, 52)


@card([(0, 0x9A), (5, 0x0C), (13, 0x94), (24, 0x0E), (52, 0x9E)], [(0, 0x4E), (12, 0x5E), (24, 0x5C), (38, 0xCA), (50, 0x94), (56, 0x92)])
def _(c):                                                               # a long way, with a full cup
    c.poly((0, 50), (0, 42), (10, 38), (18, 50))
    with c.front():
        c.horse(5, 24, "walk")
        c.rider(18, 8, (32, 15))
        c.cup(29, 8, "s")
    c.box(15, 31, 24, 32, on=0)
    c.waves(55, 61)


@card([(0, 0x9E), (6, 0x1E), (12, 0x3E), (25, 0x9E)], [(0, 0x84), (12, 0x86), (26, 0x88), (40, 0x94), (54, 0x92)])
def _(c):                                                               # she knows by the doorbell
    c.ruler(CROWNS["queen"], arms=((1, 1), (40, 1)))
    with c.front():
        c.cup(37, 28)
        c.dots(39, 23, ".#..#. #.##.# ######")                       # it has a lid, and handles
    c.dots(20, 36, ".--..--. -------- -------- .------. ..----.. ...--...")
    c.waves(56, 61)
    for x in (2, 42):
        c.dots(x, 48, ".##. #### ####")


@card([(0, 0x1C), (5, 0x1E), (12, 0x24), (20, 0x0E), (30, 0x9E), (54, 0x9E)], [(0, 0x96), (14, 0x98), (30, 0x94), (44, 0x92), (56, 0x90)])
def _(c):                                                               # rough sea, steady chair
    c.ruler(CROWNS["king"], beard=True, hair=0, arms=((1, 1), (40, 1)))
    with c.front():
        c.cup(37, 30)
    c.dots(20, 38, "-....--. -..-..-. --------. -..---.. .---....")
    for y in (47, 51, 55, 59):
        for x in range((y * 3) % 11 - 6, 48, 11):
            if y > 53 or not 6 < x < 34:
                c.dots(x, y, "..##... .#..#.. #....##")


# ================================================================ SWORDS: cold and clear
COLD = (0, 0x74), (10, 0x76), (20, 0x78), (30, 0x7A), (40, 0x7C)
STEEL = 0x0E


@card([(0, 0x0E), (4, 0x1E), (13, 0x0E), (33, 0x1C), (38, 0x3C), (48, 0x0A)], [*COLD, (48, 0x04), (55, 0x02)])
def _(c):                                                               # one clear thought
    c.poly((23, 0), (27, 5), (27, 35), (20, 35), (20, 5))
    c.line((23, 6), (23, 32), on=0)
    with c.front():
        c.dots(12, 4, "#....#....#...#....#....# #....##..###.###..##....# ##..####.######..####..## ########################## ########################## .########################. .#..##..##..##..##..##..#.")
    c.box(11, 33, 36, 36)
    c.box(21, 37, 26, 46)
    with c.front():
        c.fist(18, 38)
        c.cloud(41, 43, .9)
    c.poly((0, 54), (8, 49), (15, 54), (26, 48), (36, 54), (43, 50), (47, 53), (47, 61), (0, 61))


@card([(0, 0x0E), (14, 0x24), (24, 0x0E), (48, 0x9E)], [(0, 0x90), (12, 0x92), (24, 0x94), (36, 0x96), (43, 0x84), (54, 0x82)])
def _(c):                                                               # a draw, with both eyes shut
    c.disc(40, 6, 4.4)
    c.disc(42.5, 5, 3.6, on=0)
    c.box(18, 13, 29, 24)
    c.box(16, 12, 31, 14)
    c.box(16, 14, 16, 26)
    c.box(31, 14, 31, 26)
    c.line((18, 16), (29, 16), on=0)
    c.line((18, 19), (29, 19), on=0)
    c.dots(21, 22, "------")
    c.poly((17, 27), (30, 27), (37, 50), (37, 61), (10, 61), (10, 50))
    for s in (1, -1):
        with c.front():
            c.blade(23.5 + s * 6, 41, 23.5 - s * 23, 7, 3)
    c.waves(47, 50)
    for x0, x1 in ((19, 17), (28, 30)):
        c.line((x0, 48), (x1, 61), on=0)


@card([(0, 0x0E), (13, 0x44), (40, 0x0E)], [(0, 0x04), (10, 0x06), (20, 0x08), (32, 0x0A), (46, 0x08), (55, 0x06)])
def _(c):                                                               # that hurt
    with c.front():
        for y in range(H):
            for x in range(W):
                u, v = (x - 23.5) / 17, (27 - y) / 14
                if (u * u + v * v - 1) ** 3 - u * u * v ** 3 <= 0:
                    c.im.putpixel((x, y), 1)
    for a in ((23, 1, 23, 52), (4, 4, 36, 49), (43, 4, 11, 49)):
        with c.front():
            c.blade(*a, 3)
    for x, y in ((3, 22), (8, 36), (2, 48), (44, 24), (41, 38), (45, 50), (16, 55), (30, 57), (6, 57), (38, 56)):
        c.line((x, y), (x - 1, y + 3))


@card([(0, 0x0E), (30, 0x1C), (47, 0x0C)], [(0, 0x72), (12, 0x74), (24, 0x76), (36, 0x64), (45, 0x04), (54, 0x02)])
def _(c):                                                               # lying down, on purpose
    for x in (18, 28, 38):
        c.sword(x, 2, 24, up=False)
    c.box(2, 2, 11, 22)
    c.disc(6.5, 5, 5)
    for x, y in ((4, 5), (7, 9), (4, 14), (8, 17)):
        c.dots(x, y, "-- --")
    c.disc(7, 34, 4)                                                    # a stone knight, and his hands
    c.poly((12, 32), (36, 33), (43, 30), (44, 38), (12, 38))
    c.poly((17, 32), (22, 25), (24, 32))
    c.box(1, 40, 46, 43)
    c.box(3, 46, 44, 59)
    with c.front():
        pass
    c.line((8, 52), (39, 52), on=0, w=2)
    c.line((14, 49), (14, 56), on=0, w=2)
    c.box(1, 60, 46, 61)


@card([(0, 0x0E), (12, 0x24), (20, 0x42), (44, 0x40), (54, 0x9E)], [(0, 0x08), (8, 0x0A), (18, 0x0C), (30, 0x9A), (44, 0xCA), (52, 0x94)])
def _(c):                                                               # you won, and now you eat alone
    for x, y in ((0, 2), (22, 5), (34, 1)):
        c.dots(x, y, "...####.....### .#########.#### ####.######....")
    with c.front():
        c.person(14, 11, 41, wide=.17, arms=((27, 34), (5, 30)), legs=True)
        c.disc(14, 16, 5)
    c.dots(12, 15, "--..-- ...... ...... -...-. .---..")
    c.blade(28, 38, 28, 13)
    c.blade(3, 34, 6, 4)
    c.person(36, 28, 15)
    c.person(44, 31, 12)
    c.blade(22, 49, 46, 47)
    c.waves(55, 61)


@card([(0, 0x0E), (38, 0x20), (47, 0x9E)], [(0, 0x74), (12, 0x76), (24, 0x78), (33, 0x7A), (43, 0x84), (53, 0x82)])
def _(c):                                                               # moving on, slowly
    for k, x in enumerate((3, 8, 13, 33, 38, 43)):
        c.sword(x, 11 - k % 2 * 6, 38, up=False)
    with c.front():
        c.poly((18, 38), (20, 25), (24, 21), (28, 25), (30, 38))
        c.disc(24, 21, 4)
    c.poly((0, 38), (47, 38), (42, 46), (6, 46))
    c.line((2, 41), (45, 41), on=0)
    c.waves(49, 61)


@card([(0, 0x0E), (16, 0x24), (25, 0x42), (46, 0x20)], [(0, 0x1E), (12, 0x1C), (24, 0x2C), (36, 0x2A), (44, 0xD8), (54, 0xD6)])
def _(c):                                                               # tiptoeing off with five
    for k in range(5):
        c.blade(33 - k * 2, 29 - k * 1, 3 + k * 8, 1 + (k % 2) * 2)
    with c.front():
        c.disc(21, 20, 4.4)
        c.poly((16, 25), (27, 25), (28, 39), (17, 39))
        c.line((26, 27), (34, 30), w=3)
        c.line((18, 27), (13, 21), w=3)
        c.d.line([(19, 38), (12, 45), (6, 44)], fill=1, width=3)
        c.d.line([(26, 38), (30, 47), (27, 54)], fill=1, width=3)
    c.dots(22, 19, "-.. ... ... --.")
    c.box(24, 54, 30, 55)
    for x in (38, 43):
        c.sword(x, 34, 58, up=False)
    c.poly((0, 58), (6, 48), (12, 58))
    c.line((6, 45), (6, 48))


@card([(0, 0x0E)], [(0, 0x02), (12, 0x04), (24, 0x06), (36, 0x72), (47, 0x94), (55, 0x24)])
def _(c):                                                               # count the bars
    for k, x in enumerate((1, 6, 11, 34, 39, 44)):
        c.sword(x, 9 + k % 2 * 3, 54, up=False)
    with c.front(2):
        c.person(23, 11, 46, wide=.17)
        c.disc(23, 17, 5.6)
    c.line((16, 15), (30, 15), on=0)
    c.line((16, 18), (30, 18), on=0)
    c.dots(21, 21, "-----")
    for y in (31, 36, 41):
        c.line((10, y), (36, y - 2), on=0)
    for x, y in ((3, 58), (14, 60), (30, 59), (42, 58)):
        c.line((x, y), (x + 5, y))


@card([(0, 0x0E), (29, 0x0C), (34, 0x24), (43, 0x52), (52, 0x1E)], [(0, 0x00), (16, 0x70), (30, 0x72), (43, 0x40), (54, 0x20)])
def _(c):                                                               # three in the morning
    for k in range(9):
        y = 1 + k * 3
        c.box(8, y, 47, y)
        c.box(12 + k % 2 * 4, y - 1, 13 + k % 2 * 4, y + 1)
        c.box(5, y, 7, y)
    with c.front(2):
        c.disc(15, 34, 5.4)
        c.poly((9, 38), (22, 38), (24, 50), (6, 50))
        c.line((21, 47), (18, 36), w=3)
    c.box(1, 26, 3, 61)
    with c.front():
        c.box(5, 44, 47, 56)
    for y in range(44, 57):
        for x in range(5, 48):
            if (x // 5 + (y - 44) // 4) % 2 and (x % 5 in (1, 2, 3)) and (y - 44) % 4 in (1, 2):
                c.im.putpixel((x, y), 0)
    c.box(1, 57, 47, 59)


@card([(0, 0x0E), (43, 0x24), (47, 0x42), (55, 0x40)], [(0, 0x00), (24, 0x60), (30, 0x44), (34, 0x2C), (38, 0x1E), (42, 0x96), (47, 0x22), (56, 0x20)])
def _(c):                                                               # all ten
    for k in range(10):
        x = 3 + k * 4
        c.sword(x + 1, 6 + (k * 5) % 7 * 2, 46, up=False, w=1)
    with c.front():
        c.disc(43, 47, 4)
        c.poly((3, 47), (36, 45), (40, 49), (38, 54), (3, 53))
    c.line((2, 57), (30, 57))
    c.line((12, 60), (44, 60))


@card([(0, 0x42), (6, 0x42), (13, 0x2E), (24, 0x72), (40, 0x20), (56, 0x20)], [(0, 0x9E), (12, 0x9C), (24, 0x0E), (36, 0x0C), (46, 0xD8), (54, 0xD6)])
def _(c):                                                               # sharp eyes, and the wind is up
    page(c, lambda: c.blade(34, 33, 40, 1, 3), CAP)
    c.dots(31, 27, "####. ##### .####")
    for x, y in ((1, 9), (3, 27), (38, 44)):
        c.dots(x, y, "...###. .#...#. ....##. #######")
    c.poly((0, 52), (8, 47), (13, 52))


@card([(0, 0x0E), (5, 0x0C), (13, 0x42), (24, 0x0E), (52, 0x9E)], [(0, 0x74), (10, 0x76), (20, 0x78), (32, 0x7A), (44, 0xC8), (54, 0xC6)])
def _(c):                                                               # straight at it
    for x, y in ((0, 12), (1, 34), (2, 41)):
        c.line((x, y), (x + 9, y - 1))
    with c.front():
        c.horse(7, 27, "gallop")
        c.rider(21, 11, (32, 11))
        c.blade(30, 14, 45, 0, 2)
        c.poly((17, 18), (6, 17), (1, 23), (16, 26))
    c.tufts(57)


@card([(0, 0x0E), (6, 0x1E), (12, 0x26), (25, 0x0E), (54, 0x9E)], [(0, 0x9A), (12, 0x7A), (26, 0x74), (40, 0x72), (54, 0x70)])
def _(c):                                                               # kind, clear, and not fooled
    c.ruler(CROWNS["queen"], arms=((1, 1), (40, 1)))
    with c.front():
        c.sword(42, 4, 44, w=3)
    for x, y in ((16, 45), (27, 47)):
        c.dots(x, y, "--.-- .---. --.--")
    c.dots(1, 14, ".##.. ##### ..##.")
    c.cloud(9, 59, .8)
    c.cloud(36, 60, .8)


@card([(0, 0x0C), (5, 0x1E), (12, 0x3C), (20, 0x08), (30, 0x82), (54, 0x0E)], [(0, 0x9E), (14, 0x9C), (30, 0x9A), (44, 0x98), (54, 0x04)])
def _(c):                                                               # he has read the rules, twice
    c.ruler(CROWNS["king"], beard=True, hair=0, arms=((1, 1), (40, 1)))
    with c.front():
        c.sword(4, 3, 48, w=3)
    c.dots(14, 36, "------.------ -....-.-....- -.--.-.-.--.- -....-.-....- -.--.-.-.--.- -....-.-....- ------.------")
    c.cloud(10, 60, .9)
    c.cloud(37, 60, .9)


# ================================================================ PENTACLES: gardens and gold
LEAF = (0, 0xDE), (10, 0xDC), (22, 0xCC), (34, 0xCA)
SOIL = (47, 0xC6), (54, 0xC4)


@card([(0, 0x1C), (34, 0x3C), (45, 0x0E)], [(0, 0xC2), (14, 0xC4), (28, 0xC6), (46, 0xC4), (54, 0xC2)])
def _(c):                                                               # one good coin
    c.coin(23.5, 17, 16)
    with c.front():
        c.dots(12, 34, "...###..................... ..#####.........######..... ..########################.. .############################ ..########################### .....###################### ..........##############")
        c.cloud(43, 41, .8)
    for x, y in ((3, 50), (12, 54), (22, 50), (32, 55), (41, 51)):
        c.dots(x, y, "#.#.# .###. ..#.. ..#..")


@card([(0, 0x42), (12, 0x24), (19, 0x42), (24, 0x1E), (35, 0x42), (52, 0x9E)], [(0, 0x9E), (14, 0x9C), (28, 0x9A), (42, 0x96), (50, 0x1A)])
def _(c):                                                               # two in the air, and dancing
    c.papers((0, 0x9E), (14, 0x9C), (24, 0x94), (36, 0x9A), (45, 0x94), (56, 0x1A))
    c.dots(17, 0, "......##...... .....####..... ....######.... ....######.... ....######.... ....######.... ...########... .############. ##############")
    c.disc(23.5, 14.5, 5.4)
    c.dots(20, 13, "--...-- ....... ....... -.....- .-----.")
    c.poly((19, 21), (28, 21), (29, 41), (18, 41))
    c.d.line([(21, 40), (18, 48), (20, 56)], fill=1, width=3)
    c.d.line([(26, 40), (33, 47), (31, 55)], fill=1, width=3)
    with c.front():
        c.disc(8.5, 29.5, 8.2, ring=1.4)
        c.disc(38.5, 29.5, 8.2, ring=1.4)
        c.line((15, 25), (32, 34), w=2)
        c.line((15, 34), (32, 25), w=2)
    c.coin(8.5, 29.5, 5)
    c.coin(38.5, 29.5, 5)
    c.waves(47, 53, 3)


@card([(0, 0x1C), (28, 0x0C), (30, 0x24), (38, 0x42), (50, 0x20)], [(0, 0x02), (24, 0x04), (40, 0x06), (54, 0x04)])
def _(c):                                                               # good work, with others in it
    c.d.arc((1, 0, 46, 58), 180, 360, fill=1, width=2)
    c.coin(23.5, 9, 5.4)
    c.coin(15, 20, 5.4)
    c.coin(32, 20, 5.4)
    c.box(1, 28, 3, 61)
    c.box(44, 28, 46, 61)
    c.box(0, 27, 6, 28)
    c.box(41, 27, 47, 28)
    c.person(14, 29, 21, arms=((21, 34),), legs=True)
    c.line((21, 31), (24, 36), w=2)
    c.box(8, 50, 20, 52)
    c.box(9, 53, 10, 61)
    c.box(18, 53, 19, 61)
    c.person(29, 33, 28)
    c.person(38, 34, 27)


@card([(0, 0x1E), (10, 0x40), (13, 0x24), (24, 0x42), (28, 0x1E), (39, 0x42), (50, 0x1E)], [(0, 0x9E), (12, 0x9C), (24, 0x64), (42, 0x62), (50, 0x04)])
def _(c):                                                               # it is safe: he is sitting on it
    c.papers((0, 0x9E), (12, 0x9C), (24, 0x9A), (42, 0x0A), (50, 0x04))
    c.coin(23.5, 5, 5)
    c.dots(16, 10, "#.##.##.##.##.# ############### ###############")
    c.box(18, 13, 29, 23)
    c.face(19, 14)
    c.poly((14, 24), (33, 24), (41, 49), (6, 49))
    c.disc(23.5, 33, 8, on=0)
    c.coin(23.5, 33, 6.4)
    c.line((14, 36), (18, 38), on=0)
    for x in (0, 38):
        c.dots(x, 34, "..##...... ..##..##.. ..##..##.. .###.####. ########## #-##-##-## ########## ##-##-##-# ########## #-##-##-## ##########")
    c.coin(13, 55, 5)
    c.coin(34, 55, 5)


@card([(0, 0x1E), (32, 0x24), (38, 0x42), (55, 0x0E)], [(0, 0x00), (24, 0x90), (36, 0x92), (46, 0x94), (56, 0x9C)])
def _(c):                                                               # cold out, and there is a light on
    c.d.arc((7, 0, 40, 40), 180, 360, fill=1, width=1)
    c.box(7, 20, 7, 30)
    c.box(40, 20, 40, 30)
    c.box(7, 30, 40, 30)
    for x, y in ((23.5, 6), (15, 13), (32, 13), (15.5, 24), (31.5, 24)):
        c.coin(x, y, 4.4)
    c.line((23, 12), (23, 29))
    c.person(15, 33, 24)
    c.dots(9, 40, "-----")
    c.person(29, 36, 21, arms=((36, 45),))
    c.line((37, 40), (37, 57))
    for x, y in ((2, 4), (44, 7), (3, 18), (45, 20), (2, 34), (43, 35), (22, 38), (5, 47), (44, 48), (22, 50)):
        c.dots(x, y, "#")
        c.dots(x + 1, y + 1, "#")
    c.poly((0, 58), (14, 56), (30, 59), (47, 56), (47, 61), (0, 61))


@card([(0, 0x1C), (19, 0x24), (27, 0x42), (46, 0x34), (57, 0xC2)], [(0, 0x9E), (14, 0x9C), (28, 0xDC), (46, 0xDA), (56, 0xD8)])
def _(c):                                                               # someone giving, someone counting
    for x in (5, 14.5, 24, 33.5, 43):
        c.coin(x, 5, 4)
    c.person(23, 17, 38, arms=((38, 24), (10, 40)), wide=.2, skirt=1.25)
    c.disc(23, 22, 4.8)
    c.dots(20, 21, "--..-- ...... .----.")
    c.line((33, 25), (45, 25))                                          # the scales
    for x in (34, 44):
        c.line((x, 25), (x, 30))
        c.dots(x - 2, 31, "##### .###.")
    c.coin(8, 14, 4)
    for x, s in ((7, 1), (40, -1)):
        with c.front():
            c.person(x, 42, 18, arms=((x + 6 * s, 41), (x + 3 * s, 40)))


@card([(0, 0xC2), (14, 0x24), (22, 0x20), (30, 0x42), (44, 0x20), (54, 0x1E)], [(0, 0x9E), (12, 0x9C), (24, 0x9A), (36, 0xDA), (52, 0x24)])
def _(c):                                                               # leaning on the spade, looking at beans
    c.inks((0, 0x1E), (18, 0x1E), (34, 0x1E), (44, 0x1C), (54, 0x1E))
    c.papers((0, 0xC6), (12, 0xC4), (30, 0xC2), (44, 0xC4), (52, 0x22), (58, 0x20))
    for x, y in ((8, 6), (20, 7), (6, 18), (18, 19), (8, 31), (20, 32)):
        c.coin(x, y, 5)
    for x, y in ((14, 0), (0, 11), (13, 12), (25, 14), (0, 25), (12, 25), (24, 26), (1, 39), (14, 39), (25, 40)):
        c.dots(x, y, "#.# .#.")
    with c.front(2):
        c.person(37, 13, 42, arms=((29, 32),), wide=.16, legs=True)
        c.dots(31, 12, "...######.... ..########... #############")
    c.dots(33, 18, "--.-- ..... .---.")
    with c.front():
        c.line((28, 27), (28, 56), w=2)
        c.poly((25, 50), (31, 50), (30, 57), (28, 59), (26, 57))
        c.box(26, 27, 31, 28)
    c.coin(12, 54, 5)


@card([(0, 0x1C), (24, 0x24), (31, 0x42), (46, 0x20)], [(0, 0x9E), (14, 0x9C), (28, 0xDC), (44, 0xDA), (54, 0x1A)])
def _(c):                                                               # making the eighth one
    c.papers((0, 0x20), (16, 0x22), (30, 0x24), (46, 0x1C), (54, 0x1A))
    for k in range(5):
        c.coin(41, 5 + k * 12, 5)
    c.coin(6, 6, 5)
    c.coin(18, 6, 5)
    c.line((34, 0), (34, 61))
    with c.front():
        c.disc(10, 28, 4.6)
        c.poly((4, 33), (15, 33), (17, 47), (3, 47))
        c.line((14, 35), (22, 31), w=3)
        c.d.line([(15, 45), (22, 47), (21, 57)], fill=1, width=3)
        c.d.line([(6, 45), (8, 57)], fill=1, width=3)
    c.dots(10, 27, "..-. .... .--.")
    c.line((22, 32), (24, 25), w=2)
    c.box(20, 23, 28, 26)
    c.coin(26, 39, 4.6)
    c.box(17, 45, 32, 47)
    c.box(29, 48, 31, 61)
    c.box(1, 49, 13, 50)


@card([(0, 0x42), (10, 0x24), (22, 0x1E), (52, 0xC2)], [(0, 0xDE), (14, 0xDC), (28, 0xDA), (44, 0xC8), (54, 0xC6)])
def _(c):                                                               # a good garden
    c.inks((0, 0x1E), (11, 0x2E), (22, 0x1C), (44, 0x1E))
    c.papers((0, 0xC2), (14, 0xC4), (30, 0xC6), (44, 0xC4), (54, 0xC2))
    c.person(23, 8, 49, arms=((34, 24), (13, 32)), wide=.15, skirt=1.8)
    c.disc(23, 14, 5.2)
    c.dots(16, 8, "...########... .############. .############. ##..........## ##..........## ##..........##")
    c.dots(20, 13, "--..-- ...... .----.")
    c.dots(32, 14, "...##... ..#-##.. .######. ..#####. ..#####. ...####. ...##... ...#....")       # a bird on her hand
    for x, y in ((6, 6), (41, 6), (6, 18), (6, 30), (42, 32), (6, 42), (42, 44), (6, 54), (42, 56)):
        with c.front():
            c.coin(x, y, 4.6)


@card([(0, 0x1E), (36, 0x2C), (45, 0x4A), (54, 0x0E)], [(0, 0x40), (18, 0x42), (32, 0x44), (44, 0x24), (54, 0x22)])
def _(c):                                                               # old walls, old dogs, a full table
    c.papers((0, 0x60), (16, 0x62), (30, 0x64), (42, 0x54), (54, 0x22))
    for x, y in ((23.5, 4), (12, 9), (35, 9), (12, 20), (35, 20), (23.5, 15), (23.5, 26), (12, 31), (35, 31)):
        with c.front():
            c.coin(x, y, 4.4)
    c.box(0, 0, 3, 61)
    c.box(44, 0, 47, 61)
    for y in range(3, 61, 5):
        c.line((0, y), (3, y), on=0)
        c.line((44, y + 2), (47, y + 2), on=0)
    with c.front():
        c.poly((8, 58), (9, 45), (15, 40), (21, 46), (22, 58))
        c.disc(14.5, 40, 4)
    with c.front():
        c.coin(23.5, 40, 4.4)
    c.dots(26, 47, "##.........# .##......### ..#.....#### ..########.. ..########.. ..########.. ..##...##... ..##...##... ..##...##... ..##...##...")


@card([(0, 0x42), (6, 0x42), (13, 0x24), (24, 0xC2), (40, 0x20), (56, 0x20)], [*LEAF, *SOIL])
def _(c):                                                               # a beginner, and a good sign
    page(c, lambda: c.coin(37, 20, 7), CAP)
    c.dots(29, 26, "#### ####")
    for x in (3, 38):
        c.disc(x + 3, 44, 4)
        c.box(x + 3, 48, x + 4, 52)


@card([(0, 0xC2), (5, 0x04), (13, 0x40), (24, 0x00), (52, 0x20)], [(0, 0x1E), (12, 0x1C), (24, 0xDC), (40, 0xDA), (52, 0x24)])
def _(c):                                                               # standing still, and so is he
    with c.front():
        c.horse(5, 24, "stand")
        c.rider(18, 8, (30, 16))
        c.coin(33, 13, 5)
    c.box(14, 31, 24, 32, on=0)
    for x in range(1, 47, 5):
        c.line((x, 56), (x + 2, 54))
        c.line((x + 2, 60), (x + 4, 58))


@card([(0, 0x42), (6, 0x1E), (12, 0x22), (25, 0x42), (47, 0x20), (57, 0xC0)], [(0, 0xDC), (12, 0xDE), (26, 0xCA), (40, 0xC8), (55, 0xC6)])
def _(c):                                                               # soup on, and a rabbit by the door
    c.ruler(CROWNS["queen"], arms=((1, 1), (40, 1)))
    with c.front():
        c.coin(23.5, 38, 7.5)
    with c.front():
        c.dots(36, 47, ".##.##.... .##.##.... .##.##.... .######... ##-#####.. ######### .########. ..######## ..######## .#########")
    c.tufts(58, (2, 12, 23))
    for x, y in ((1, 10), (43, 12), (1, 24), (42, 26)):
        c.dots(x, y, ".#.# ###. .##. #.#.")


@card([(0, 0x20), (5, 0x1E), (12, 0x22), (20, 0x00), (30, 0x62), (46, 0x60), (54, 0x1E)], [(0, 0xDC), (14, 0xDA), (30, 0xCA), (44, 0xC8), (54, 0x40)])
def _(c):                                                               # done well, and the chair is comfy
    c.ruler(CROWNS["king"], beard=True, hair=0, arms=((1, 1), (40, 1)))
    with c.front():
        c.coin(37, 36, 7)
    for x, y in ((12, 40), (20, 46), (9, 49), (24, 38), (29, 50)):
        c.dots(x, y, ".-.- ---- .--.")
    c.dots(1, 30, "#.....# ##...## .#####. .#-#-#. .#####. ..###..")
    c.box(0, 57, 47, 58)


if __name__ == "__main__":
    from cards import show
    suit = int(sys.argv[2]) if len(sys.argv) > 2 else -1
    show([f() for n, f in enumerate(DECK) if suit < 0 or n // 14 == suit], sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 3, 5 if suit >= 0 else 14)
