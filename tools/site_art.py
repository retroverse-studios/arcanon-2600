"""What the web page takes from the cards: the tab icon, their pictures, and the wall of cards.

    python3 tools/site_art.py        writes site/assets/icon.svg, site/img/card-*.png and the wall in site/index.html
"""
import html, os

from PIL import Image

import cards, pack, readings
from minor_words import SUITS
from palette import rgb
from web_data import small, titled

FOR = {"WANDS": "doing", "CUPS": "feelings", "SWORDS": "thinking", "PENTACLES": "work and money"}

SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site")


def picture(c, sx=7, sy=8):
    """A card at a television's shape, or near it, with every dot sharp."""
    im = Image.new("RGB", (cards.W, cards.H))
    for y in range(cards.H):
        for x in range(cards.W):
            im.putpixel((x, y), rgb(c.ink[y] if c.im.getpixel((x, y)) else c.paper[y]))
    return im.resize((cards.W * sx, cards.H * sy), Image.NEAREST)


def wall():
    """The 22, then a wall for each suit."""
    out = []
    for n, (name, ways) in enumerate(readings.readings().items()):
        if n >= pack.MAJORS and (n - pack.MAJORS) % 14 == 0:
            suit = SUITS[(n - pack.MAJORS) // 14]
            out.append(f'  </div>\n  <h3 id="{suit.lower()}">{suit.title()}, for {FOR[suit]}</h3>\n  <div class="wall">\n')
        up, down = (html.escape(small(" ".join(w[readings.TRY]))) for w in ways)
        title = titled(name)
        out.append(f'    <button class="tarot" type="button" data-up="{up}" data-down="{down}">'
                   f'<img src="img/card-{n:02d}.png" width="336" height="496" alt="" loading="lazy">'
                   f'<b>{f"{n}. " if n < pack.MAJORS else ""}{title}</b><span>{up}</span></button>\n')
    return "".join(out)


def main():
    for old in os.listdir(os.path.join(SITE, "img")):
        if old.startswith("card-"):
            os.remove(os.path.join(SITE, "img", old))
    for n, f in enumerate(pack.DECK + [cards.back]):
        picture(f()).save(os.path.join(SITE, "img", f"card-{n:02d}.png" if n < pack.N else "card-back.png"), optimize=True)
    star = ".....#..... ....###.... .....#..... #...###...# ##.#####.## ########### ##.#####.## #...###...# .....#..... ....###.... .....#.....".split()
    d = "".join(f"M{x + 1} {y + 3}h1v1h-1z" for y, r in enumerate(star) for x, v in enumerate(r) if v == "#")
    with open(os.path.join(SITE, "assets", "icon.svg"), "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 0 17 17"><rect width="13" height="17" rx="1.5" fill="#50129a"/>'
                f'<path fill="#fcfc54" d="{d}"/></svg>\n')
    page = os.path.join(SITE, "index.html")
    text = open(page).read()
    a, b = "<!-- wall -->\n", "    <!-- /wall -->"
    i, j = text.index(a) + len(a), text.index(b)
    with open(page, "w") as f:
        f.write(text[:i] + wall() + text[j:])


if __name__ == "__main__":
    main()
