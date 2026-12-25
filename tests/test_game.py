"""Check the cartridge against tools/cards.py and tools/data.py.

    python3 tests/test_game.py          (after make)

Drives the ROM with the joystick in the kit's cycle-exact 6507. Each of the
three cards is turned over both ways up, and every dot, ink and paper is
compared with the drawing, and the words with tools/data.py. The shuffle is
run 12,000 times to see that every card is as likely in every place. Then
buttons at random, and the checks every kit cartridge owes: every frame 262
lines, no stray read or write, the stack clear.
"""
import os, random, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
import cards, data                  # noqa: E402, E401
from font import G, uncells         # noqa: E402

ROM, SYM = (os.path.join(ROOT, "build", "arcanon." + e) for e in ("bin", "sym"))
GLYPH = {tuple(rows): ch for ch, rows in G.items()}
DECK = [f() for f in cards.DECK]


class Game(Lab):
    def until(self, what, limit=400):
        for _ in range(limit):
            if what():
                return
            self.frame()
        raise AssertionError("never happened")

    def ready(self):
        self.until(lambda: self.z("room") == 0 and not self.z("clearing") and self.z("nextroom") == 0xFF
                   and not self.z("tcols") and not self.z("thalf") and self.z("up") == self.z("want"))

    def shuffle(self, frames):
        self.ready()
        for _ in range(frames):
            self.frame(fire=True)
        self.until(lambda: self.z("state") == 3)
        self.ready()

    def words(self, row):
        lit = self.picture()
        cell = [tuple("".join("#" if (c * 4 + i, row + r) in lit else "." for i in range(4)) for r in range(5)) for c in range(24)]
        return uncells("".join(GLYPH.get(c, "?") for c in cell)).strip()

    def shown(self):
        """The card in the RAM, as the kernel reads it: dots, inks and papers, top row first."""
        ram, flip = self.m.e3ram[1], self.z("cflip")
        at = [0, 62, 124, 186, 256, 318, 380, 442]
        rows = []
        for y in reversed(range(62)):
            b = [ram[a + y] for a in at]
            dots = "".join(f"{v:08b}"[::-1] if flip else f"{v:08b}" for v in b[:6])
            rows.append((dots, b[6], b[7]))
        return rows


def drawn(c, flip):
    rows = [("".join("1" if c.im.getpixel((x, y)) else "0" for x in range(48)), c.ink[y], c.paper[y]) for y in range(62)]
    return [(d[::-1], i, p) for d, i, p in reversed(rows)] if flip else rows


def turn_over(which):
    """Shuffle, look for card `which` on the table, and turn it over."""
    g = Game(ROM, SYM)
    out = []
    g.shuffle(11 + 7 * which)
    deck = [g.z("deck", i) for i in range(6)]
    out.append((sorted(deck) == list(range(6)), f"the table holds each card both ways up: {deck}"))
    while g.z("sel") != deck.index(which):
        g.press("R" if which % 2 else "L")
        g.ready()
    out.append((g.z("up") == 1 << g.z("sel"), "only the chosen card is raised"))
    g.press(fire=True)
    g.until(lambda: g.z("room") == 1 and not g.z("clearing") and g.z("cstep") == 1)
    out.append((g.shown() == drawn(cards.back(), 0), "the back is shown first, dot for dot"))
    g.until(lambda: g.z("cstep") == 4)
    c, flip = DECK[which >> 1], which & 1
    out.append((g.shown() == drawn(c, flip), f"{c.name}{' upside down' if flip else ''}: every dot and colour"))
    said = (g.words(67), g.words(74))
    want = (c.name + (" UPSIDE DOWN" if flip else ""), data.SAYS[c.name][flip])
    out.append((said == want, f"its words: {said}"))
    g.press(fire=True)
    g.ready()
    out.append((g.z("state") == 0, "fire goes back to the table"))
    g.finish(out)
    return out


def fair(seed):
    """The cartridge's own five swaps, run over and over from wherever the dice are."""
    g = Game(ROM, SYM)
    g.ready()
    m, z = g.m, lambda n: g.sym[n] & 0x7F
    rng = random.Random(seed)
    for i in range(4):
        m.ram[z("rnd") + i] = rng.randrange(1, 256)
    seen = [[0] * 6 for _ in range(6)]
    orders = {}
    halt = 0xFFF0
    for _ in range(3000):
        m.ram[z("deal")] = 5
        for i in range(6):
            m.ram[z("deck") + i] = i
        while m.ram[z("deal")]:
            for name in ("Rand", "TaDeal"):             # a frame's worth
                m.push((halt - 1) >> 8)
                m.push((halt - 1) & 0xFF)
                m.e3slice, m.e3bank = 0, None
                m.pc = g.sym[name]
                while m.pc != halt:
                    m.step()
        d = tuple(m.ram[z("deck") + i] for i in range(6))
        orders[d] = orders.get(d, 0) + 1
        for i, c in enumerate(d):
            seen[i][c] += 1
    return seen, orders


def anyhow(seed):
    """Buttons and stick at random."""
    g, rng, out = Game(ROM, SYM), random.Random(seed), []
    while g.n < 2500:
        stick, fire = rng.choice(["", "", "L", "R", "U", "D"]), rng.random() < .5
        sel, res = rng.random() < .05, rng.random() < .05
        for _ in range(rng.choice([1, 2, 5, 20])):
            g.frame(stick, fire, res, sel)
    out.append((sorted(g.z("deck", i) for i in range(6)) == list(range(6)), f"buttons at random, {seed}: no card lost"))
    g.finish(out)
    return out


if __name__ == "__main__":
    results = []
    with ProcessPoolExecutor(6) as pool:
        turns = [pool.submit(turn_over, w) for w in range(6)]
        fairs = [pool.submit(fair, s) for s in range(4)]
        wild = [pool.submit(anyhow, s) for s in range(4)]
        for t in turns:
            results += t.result()
        seen, orders = [[0] * 6 for _ in range(6)], {}
        for f in fairs:
            s, o = f.result()
            seen = [[a + b for a, b in zip(x, y)] for x, y in zip(seen, s)]
            for k, v in o.items():
                orders[k] = orders.get(k, 0) + v
        for t in wild:
            results += t.result()
    n = sum(seen[0])
    chi = sum((v - n / 6) ** 2 / (n / 6) for row in seen for v in row)
    results.append((chi < 52.6, f"{n} shuffles: every card in every place, chi-square {chi:.1f} (25 is typical, over 52.6 would be 1 in 1,000)"))
    chi = sum((orders.get(k, 0) - n / 720) ** 2 / (n / 720) for k in __import__("itertools").permutations(range(6)))
    results.append((chi < 842, f"all 720 orders come up: {len(orders)}, chi-square {chi:.0f} (719 is typical, over 842 would be 1 in 1,000)"))
    report(results)
