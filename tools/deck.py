#!/usr/bin/env python3
"""The cards to print and cut out, and two posters.

    python3 tools/deck.py OUT_DIR

Writes, in OUT_DIR:
  arcanon-deck-a4.pdf, arcanon-deck-letter.pdf          the 22: eight fronts, then their backs, three times
  arcanon-deck-78-a4.pdf, arcanon-deck-78-letter.pdf    all 78, ten times
  arcanon-poster-a3.pdf, arcanon-poster-78-a3.pdf       a poster of each. They are A3, and print well at A2
  deck-small.jpg, poster-small.jpg, poster-78-small.jpg small ones for the web page

A card is 70 by 100 mm: a little under A7, so A7 sleeves and laminating pouches
fit it, and eight go on an A4 sheet with a margin a home printer can manage. On
US Letter they are 66 by 94 mm. The backs are in the same places as the fronts
whichever way the paper is turned over, and look the same upside down, so
nothing gives an upside-down card away. White borders forgive a printer that is
a millimetre out. Two cards are left over, from 22 and from 78, and say how to play.

The pictures are the cartridge's, from tools/cards.py, and the names are in its
own lettering, from tools/font.py. Chrome makes the PDFs, so every dot stays
sharp at any size. Needs Pillow, Chrome and pdftoppm.
"""
import base64, io, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

import cards, pack as whole, qr
import readings as R
from data import LETTERS
from font import G, cells
from site_art import picture

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SITE = "arcanon-2600.retroverse.studio"
NIGHT, GOLD, PAPER, SOFT = "#170a2b", "#f4cf5c", "#fbf3e4", "#cdbbe4"
SHEETS = {"a4": (297, 210, 70, 100), "letter": (279.4, 215.9, 66, 94.3)}      # across, down, and a card


def img(im, css=""):
    b = io.BytesIO()
    im.save(b, "PNG")
    return f'<img src="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}" style="{css}">'


def dots(rows, colour, dot, high=None):
    """Rows of # and . as an SVG, each dot `dot` mm wide."""
    high = high or dot * 8 / 7
    w, h = len(rows[0]), len(rows)
    path = "".join(f"M{x} {y}h{n}v1h-{n}z" for y, r in enumerate(rows) for x, n in runs(r))
    return (f'<svg width="{w * dot:.3f}mm" height="{h * high:.3f}mm" viewBox="0 0 {w} {h}" preserveAspectRatio="none" '
            f'shape-rendering="crispEdges"><path fill="{colour}" d="{path}"/></svg>')


def runs(r):
    x = 0
    while x < len(r):
        n = 0
        while x + n < len(r) and r[x + n] == "#":
            n += 1
        if n:
            yield x, n
        x += n + 1


def line(text):
    """A line in the cartridge's lettering, 5 rows, with nothing blank at its ends."""
    rows = ["".join(G[c][y] for c in cells(text)) for y in range(5)]
    left = min(r.index("#") for r in rows if "#" in r)
    right = max(r.rindex("#") for r in rows if "#" in r)
    return [r[left:right + 1] for r in rows]


def title():
    return ["." .join(LETTERS[c].split()[y] for c in "ARCANON") for y in range(12)]


def name(i):
    return f"{i} {whole.DECK[i]().name}" if i < whole.MAJORS else whole.DECK[i]().name


def chrome(html, out):
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "page.html")
        with open(page, "w") as f:
            f.write('<!doctype html><meta charset="utf-8">' + html)
        for go in (1, 2, 3):                                # a busy computer can make it give up
            try:
                return subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={d}/profile",
                                       f"--print-to-pdf={out}", "file://" + page], check=True, capture_output=True, timeout=60)
            except subprocess.SubprocessError:
                if go == 3:
                    raise


# ------------------------------------------------------------------ the pack
def extra_play(k):
    rows = [("ONE CARD", ["TODAY"]), ("THREE", ["SITUATION", "THE SNAG", "SUGGESTION"]),
            ("FIVE", ["THE HEART", "BEHIND IT", "A HELP", "THE SNAG", "SUGGESTION"]), ("YES OR NO", ["THREE CARDS.", "RIGHT WAY UP: YES", "UPSIDE DOWN: NO"])]
    h = dots(line("HOW TO PLAY"), "#5a2a9a", .72 * k)
    h += f'<p>{dots(line("THINK OF A QUESTION."), "#222", .42 * k)}{dots(line("SHUFFLE. TURN OVER"), "#222", .42 * k)}{dots(line("A CARD FOR EACH PLACE."), "#222", .42 * k)}</p>'
    for n, lines in rows:
        h += "<p>" + dots(line(n), "#b03030", .5 * k) + "".join(dots(line(t), "#222", .42 * k) for t in lines) + "</p>"
    return f'<div class="say">{h}</div>'


def extra_code(k):
    code = qr.code(qr.VERSION, qr.alnum(qr.SITE) + qr.octets("#pack"))
    q = dots(["".join("#" if v else "." for v in r) for r in code], "#170a2b", 1.5 * k, 1.5 * k)
    h = dots(title(), "#5a2a9a", .56 * k) + f'<p style="margin:{5 * k}mm 0">{dots(line("WHAT DID THEY SAY?"), "#b03030", .5 * k)}</p>' + q
    h += f'<p style="margin-top:{5 * k}mm">' + "".join(dots(line(t), "#222", .42 * k) for t in ("POINT A PHONE HERE", "AND GIVE IT YOUR CARDS")) + "</p>"
    h += "<p>" + "".join(dots(line(t), "#222", .42 * k) for t in ("FOR FUN.", "IT PREDICTS NOTHING")) + "</p>"
    return f'<div class="say">{h}</div>'


def pack(size, many=whole.MAJORS):
    pw, ph, cw, ch = SHEETS[size]
    k = cw / 70                                             # everything on a card, to its size
    mx, my = (pw - 4 * cw) / 2, (ph - 2 * ch) / 2
    wide, high = 56 * k, 56 * k * 62 * 8 / (48 * 7)
    pic = f"width:{wide}mm;height:{high}mm;display:block;image-rendering:pixelated"
    fronts = [f'{img(picture(f(), 1, 1), pic)}<div class="name">{dots(line(name(i)), "#170a2b", .58 * k)}</div>' for i, f in enumerate(whole.DECK[:many])]
    fronts += [extra_play(k), extra_code(k)]
    back = f'<div class="back">{img(picture(cards.back(), 1, 1), f"width:{61 * k}mm;height:{91 * k}mm;display:block;image-rendering:pixelated")}</div>'

    def sheet(inside):
        h = '<section>'
        for n, c in enumerate(inside):
            h += f'<div class="card" style="left:{mx + n % 4 * cw}mm;top:{my + n // 4 * ch}mm">{c}</div>'
        for x in range(5):                                  # where to cut: in the margins only
            for y0 in (0, ph - my + .6):
                h += f'<i style="left:{mx + x * cw - .05}mm;top:{y0}mm;width:.1mm;height:{my - .6}mm"></i>'
        for y in range(3):
            for x0 in (0, pw - mx + .6):
                h += f'<i style="left:{x0}mm;top:{my + y * ch - .05}mm;height:.1mm;width:{mx - .6}mm"></i>'
        return h + "</section>"
    css = f"""<style>@page {{ size:{pw}mm {ph}mm; margin:0; }} body {{ margin:0; }} svg {{ display:block; }}
section {{ position:relative; width:{pw}mm; height:{ph}mm; overflow:hidden; break-after:page; }} section:last-child {{ break-after:auto; }}
.card {{ position:absolute; box-sizing:border-box; width:{cw}mm; height:{ch}mm; padding-top:{6 * k}mm; display:flex; flex-direction:column; align-items:center; overflow:hidden; }}
.name {{ flex:1; display:flex; align-items:center; padding-bottom:{1.4 * k}mm; }}
.back {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; }}
.say {{ display:flex; flex-direction:column; align-items:center; }} .say p {{ margin:{2.2 * k}mm 0 0; display:flex; flex-direction:column; align-items:center; gap:{1.05 * k}mm; }}
i {{ position:absolute; background:#000; }}</style>"""
    return css + "".join(sheet(fronts[n:n + 8]) + sheet([back] * 8) for n in range(0, len(fronts), 8))


# ------------------------------------------------------------------ the poster
def poster():
    cw, gap = 43.5, 4                                       # five, six, six and five across an A3 sheet
    high = cw * 62 * 8 / (48 * 7)
    h, i = "", 0
    for n in (5, 6, 6, 5):
        h += '<div class="row">'
        for _ in range(n):
            h += f'<div>{img(picture(cards.DECK[i](), 1, 1), f"width:{cw}mm;height:{high}mm;display:block;image-rendering:pixelated")}{dots(line(name(i)), GOLD, .47)}</div>'
            i += 1
        h += "</div>"
    foot = "".join(dots(line(t), c, d) for t, c, d in (("THE 22 CARDS, AS AN ATARI 2600 DRAWS THEM", PAPER, .8), (SITE.upper(), SOFT, .55)))
    return f"""<style>@page {{ size:297mm 420mm; margin:0; }} body {{ margin:0; }} svg {{ display:block; }}
main {{ width:297mm; height:420mm; background:{NIGHT}; display:flex; flex-direction:column; align-items:center; justify-content:space-between; box-sizing:border-box; padding:15mm 0 13mm; overflow:hidden; -webkit-print-color-adjust:exact; }}
.row {{ display:flex; gap:{gap}mm; }} .row div {{ display:flex; flex-direction:column; align-items:center; gap:2.6mm; }}
footer {{ display:flex; flex-direction:column; align-items:center; gap:3.4mm; }}</style>
<main>{dots(title(), GOLD, 2.3)}{h}<footer>{foot}</footer></main>"""


def poster_all():
    """All 78, on its side: two rows of eleven, then a row to a suit."""
    cw, gap = 24.6, 2.6
    high = cw * 62 * 8 / (48 * 7)
    h, i = "", 0
    for n in (11, 11, 14, 14, 14, 14):
        h += '<div class="row">'
        for _ in range(n):
            h += f'<div>{img(picture(whole.DECK[i](), 1, 1), f"width:{cw}mm;height:{high}mm;display:block;image-rendering:pixelated")}{dots(line(name(i)), GOLD, .29)}</div>'
            i += 1
        h += "</div>"
    foot = "".join(dots(line(t), c, d) for t, c, d in (("ALL 78 CARDS, AS AN ATARI 2600 DRAWS THEM", PAPER, .6), (SITE.upper(), SOFT, .42)))
    return f"""<style>@page {{ size:420mm 297mm; margin:0; }} body {{ margin:0; }} svg {{ display:block; }}
main {{ width:420mm; height:297mm; background:{NIGHT}; display:flex; flex-direction:column; align-items:center; justify-content:space-between; box-sizing:border-box; padding:8mm 0 8mm; overflow:hidden; -webkit-print-color-adjust:exact; }}
.row {{ display:flex; gap:{gap}mm; }} .row div {{ display:flex; flex-direction:column; align-items:center; gap:1.5mm; }}
footer {{ display:flex; align-items:center; gap:12mm; }}</style>
<main>{dots(title(), GOLD, 1.35)}{h}<footer>{foot}</footer></main>"""


def small(pdf, page, wide, out):
    base = os.path.splitext(out)[0]
    subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-singlefile", "-scale-to-x", str(wide * 2), "-scale-to-y", "-1", "-png", pdf, base + "-big"], check=True)
    im = Image.open(base + "-big.png").convert("RGB")
    im.resize((wide, round(im.height * wide / im.width)), Image.LANCZOS).save(out, quality=85)
    os.remove(base + "-big.png")


def main(out):
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    todo = [(pack(size, n), f"arcanon-deck-{tag}{size}.pdf") for size in SHEETS for n, tag in ((whole.MAJORS, ""), (whole.N, "78-"))]
    todo += [(poster(), "arcanon-poster-a3.pdf"), (poster_all(), "arcanon-poster-78-a3.pdf")]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda t: chrome(t[0], os.path.join(out, t[1])), todo))
    small(os.path.join(out, "arcanon-poster-78-a3.pdf"), 1, 1000, os.path.join(out, "poster-78-small.jpg"))
    small(os.path.join(out, "arcanon-deck-a4.pdf"), 5, 900, os.path.join(out, "deck-small.jpg"))
    small(os.path.join(out, "arcanon-poster-a3.pdf"), 1, 700, os.path.join(out, "poster-small.jpg"))
    print(f"the pack and the poster in {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
