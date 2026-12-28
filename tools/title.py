"""The title screen: the Fool, looking over a fan of five cards, and the dog.

    python3 tools/title.py OUT.png [SCALE]      a look at it, in its colours

96 dots by 80 rows. A row has one colour, by the kernel's zones (ZoneOf in
src/cart_fixed.inc): the name in rows 0-17, then a colour every three rows down
to 62, and two lines of words. The eyes and the tail move: src/title.inc copies
other versions of the few rows they are in.
"""
import math, sys

from PIL import Image, ImageDraw, ImageFilter

W, H, ASPECT = 96, 80, 1.17
FX, PIVOT = 40, 74                              # the middle of the fan, and the point it opens from
EYES = ["ahead", "left", "right", "shut"]
EYE_ROW, EYE_ROWS, EYE_COL = 28, 8, 4           # the rows and the two columns the eyes are in
TAIL_ROW, TAIL_ROWS, TAIL_COL = 47, 16, 11
SAY = ["WHAT IS ON YOUR MIND?", "DOWN: HOW IT WORKS", "THE CARDS DO NOT KNOW.", "THE DOG MIGHT.", "22 CARDS, OR ALL 78",
       "LEFT, RIGHT: YOUR READER"]
READERS = ["A CHEEKY READER", "A WARM READER", "A MYSTERIOUS READER"]        # when one is chosen
FIRE = "FIRE: TAKE A SEAT"
# The eyes: which, and for how many frames.
LOOKS = [(0, 110), (1, 45), (0, 40), (2, 60), (0, 70), (3, 6), (0, 8), (3, 6)]
# The colours of the 23 zones, the top first: the name, the scene, the words.
HUE = [0x1E, 0x1E, 0x1E, 0x1C, 0x2A, 0x2A,
       0x1E, 0x1C, 0x1C, 0x2C, 0x3C, 0x3C, 0x5C, 0x5A, 0x6C, 0x6A, 0x7C, 0x7A, 0x8A, 0x8A, 0x9A, 0x0E, 0x2C]

HAT = """
.....##...............
......####............
.......####...........
........####..........
.........####.........
......########........
....############......
...##############.....
..################....
..################....
######################
"""
DOG = """
...##............
..#####..........
.#######.........
##-######........
#########........
########.........
...######........
...#######.......
..##########.....
..###########....
..############...
..############...
..##.#########...
..##.#########...
..##.########....
.###.##########..
"""
ICONS = {-40: "..#.. ..#.. ##### .###. ##.##", -20: "..###. .##... ##.... ##.... .##... ..###.", 0: "#..#..# .#####. .#####. ####### .#####. .#####. #..#..#",
         20: ".##.##. ####### ####### .#####. ..###.. ...#...", 40: "##### ##### .###. ..#.. .###."}


def scene(g, eyes=0, tail=0):
    """Draw it on g, rows of dots that hold the name already."""
    im = Image.new("1", (W, H), 0)

    def dots(im, x, y, art, on=1):
        for j, row in enumerate(art.split()):
            for i, ch in enumerate(row):
                if ch in "#-" and 0 <= x + i < W and 0 <= y + j < 63:
                    im.putpixel((x + i, y + j), int((ch == "#") == bool(on)))

    def front(new):
        im.paste(0, (0, 0), new.convert("L").filter(ImageFilter.MaxFilter(3)).convert("1"))
        im.paste(1, (0, 0), new)
    dots(im, FX - 12, 18, HAT)
    d = ImageDraw.Draw(im)
    d.rectangle((FX - 9, 30, FX + 8, 40), fill=1)                       # the face, down to the cards
    dx = {1: -1, 2: 1}.get(eyes, 0)
    for x in (FX - 6, FX + 1):
        if eyes == 3:
            d.line((x, 32, x + 4, 32), fill=0)
        else:
            d.rectangle((x, 30, x + 4, 33), fill=0)
            d.rectangle((x + 1 + 1 * dx + (dx > 0), 31, x + 2 + 1 * dx + (dx > 0), 32), fill=1)
    for a in (-40, 40, -20, 20, 0):                                     # the cards, the middle one in front
        t = math.radians(a)
        new = Image.new("1", (W, H), 0)

        def at(u, v):                                                   # u across, v up from the pivot
            return FX + (u * math.cos(t) + v * math.sin(t)) * ASPECT, PIVOT - v * math.cos(t) + u * math.sin(t)
        ImageDraw.Draw(new).polygon([at(-6.5, 37), at(6.5, 37), at(6.5, 5), at(-6.5, 5)], fill=1)
        x, y = at(0, 31)
        rows = ICONS[a].split()
        dots(new, round(x - len(rows[0]) / 2), round(y - len(rows) / 2), ICONS[a], 0)
        front(new)
    dots(im, 77, 47, DOG)
    dots(im, 91, 53, ("...# ..## ..## .##. ###." if tail else ".... .... ...# ..## ####"))
    d = ImageDraw.Draw(im)
    for y in range(18, 42):                                             # the moon
        for x in range(74, 96):
            k = math.hypot((x - 84) / ASPECT, y - 27)
            if k < 6.4 and math.hypot((x - 87) / ASPECT, y - 25.5) >= 5.4:
                im.putpixel((x, y), 1)
    for x, y in ((8, 22), (18, 33), (68, 34), (66, 20), (3, 38)):
        dots(im, x, y, ".#. ### .#.")
    for y in range(18, 63):
        for x in range(W):
            g[y][x] = int(im.getpixel((x, y)) > 0)
    return g


def look(path, g, scale=4):
    from palette import rgb
    zone = [z // 3 if z < 63 else 21 if z < 71 else 22 for z in range(H)]
    im = Image.new("RGB", (W, H))
    for y in range(H):
        for x in range(W):
            if g[y][x]:
                im.putpixel((x, y), rgb(HUE[zone[y]]))
    im.resize((int(W * 1.71 * scale), H * 2 * scale), 0).save(path)


if __name__ == "__main__":
    import data
    look(sys.argv[1], scene(data.name()), int(sys.argv[2]) if len(sys.argv) > 2 else 4)
