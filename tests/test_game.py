"""Check the cartridge against tools/cards.py, tools/readings.py and tools/data.py.

    python3 tests/test_game.py          (after make)

Drives the ROM with the joystick in the kit's cycle-exact 6507. All 22 cards
are turned over, both ways up, in all five places of the five-card spread, and
every dot, ink and paper is compared with the drawing, and every word with the
readings. The other spreads, the answers to yes or no, and the page with the
whole reading are played through too. The shuffle is run 12,000 times to see
that every card is as likely in every place. The QR code is made for readings of
all 78 cards, those still to come among them, and every square compared with
tools/qr.py, which is compared with another QR maker. Then buttons at random, and the
checks every kit cartridge owes: every frame 262 lines, no stray read or
write, the stack clear.
"""
import os, random, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
import cards, data, qr              # noqa: E402, E401
import readings as R                # noqa: E402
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


SAID = R.readings()
TABLE = data.table()
BACK = [[0] * 16 for _ in range(data.HOP)] + data.small_back() + [[0] * 16 for _ in range(data.HOP)]


def table_dots(gone, up):
    """The table as it should be, above the words: cards taken are gaps, and one may be raised."""
    g = [row[:] for row in TABLE[:64]]
    for n in range(6):
        for y in range(data.HIGH + data.HOP):
            row = [0] * 16 if gone >> n & 1 else BACK[y + (data.HOP if up >> n & 1 else 0)]
            g[data.TOP - data.HOP + y][n * 16:n * 16 + 16] = row
    return {(x, y) for y, r in enumerate(g) for x, v in enumerate(r) if v}


def one_reading(g, spread, rng, out, deck=None, again=True):
    """Choose a spread, shuffle, pick a card for each place, and read it all, by the joystick alone.
    deck: the six cards to put on the table once they have been shuffled."""
    g.ready()
    name, places = R.SPREADS[spread]
    while g.z("spread") != spread:
        g.press(rng.choice("LR")) if rng.random() < .8 else g.press(select=True)
        g.ready()
    bad = []
    say = lambda what, ok: ok or bad.append(what)
    say("the table's words", (g.words(65), g.words(73)) == (name, data.TABLE["SAY_HOLD"]))
    for _ in range(rng.randrange(8, 30)):
        g.frame(fire=True)
    say("the shuffle's words", (g.words(65), g.words(73)) == (data.TABLE["SAY_ASK" if spread == 3 else "SAY_THINK"], data.TABLE["SAY_LET"]))
    g.until(lambda: g.z("state") == 3)
    g.ready()
    if deck:
        for i, c in enumerate(deck):
            g.m.ram[(g.sym["deck"] & 0x7F) + i] = c
    on = [g.z("deck", i) for i in range(6)]
    say(f"six different cards: {on}", len({c >> 1 for c in on}) == 6 and max(on) < 44)
    left, took = list(range(6)), []
    for at, place in enumerate(places):
        gone = sum(1 << n for n in range(6) if n not in left)
        say("the table's words", (g.words(65), g.words(73)) == (R.PLACES[place][0], data.TABLE["SAY_TURN"]))
        want = left[at % len(left)] if deck else rng.choice(left)
        way = rng.choice("LR")
        while g.z("sel") != want:
            was = left.index(g.z("sel"))
            g.press(way)
            g.ready()
            say("a push goes to the next card that is there", g.z("sel") == left[(was + (1 if way == "R" else -1)) % len(left)])
        say("the table's picture", {d for d in g.picture() if d[1] < 64} == table_dots(gone, 1 << want))
        g.press(fire=True)
        left.remove(want)
        took.append(on[want])
        g.until(lambda: g.z("room") == 1 and not g.z("clearing") and g.z("cstep") == 1)
        say("the back is shown first", g.shown() == drawn(cards.back(), 0))
        g.until(lambda: g.z("cstep") == 4)
        card_page(g, place, on[want], say)
        g.press(fire=True)
        if at + 1 < len(places):
            g.ready()
    list_page(g, spread, took, rng, say, again)
    out.append((not bad, f"{name} {[cards_name(c) for c in took]}" + (f": WRONG {bad[:4]}" if bad else "")))
    return took


def cards_name(c):
    return DECK[c >> 1].name + (" (down)" if c & 1 else "")


def card_page(g, place, c, say):
    card, flip = DECK[c >> 1], c & 1
    say(f"{cards_name(c)}: every dot and colour", g.shown() == drawn(card, flip))
    said = (g.words(67), g.words(74))
    say(f"its place and name: {said}", said == (R.PLACES[place][1 + flip], card.name))
    g.press(fire=True)
    g.until(lambda: g.z("cpage") == 1 and g.z("cstep") == 4)
    said = (g.words(67), g.words(74))
    say(f"what {cards_name(c)} says for {place}: {said}", said == R.reading(card.name, flip, place))


def list_page(g, spread, took, rng, say, again):
    places = R.SPREADS[spread][1]
    there = lambda: g.z("room") == 2 and not g.z("clearing") and g.z("ldraw") == 28 and g.z("nextroom") == 0xFF
    g.until(there)
    want = [t for p, c in zip(places, took) for t in (R.PLACES[p][1 + (c & 1)], DECK[c >> 1].name)]
    if spread == 3:
        want += ["", *R.VERDICT[sum(1 for c in took if not c & 1)], ""]
    want += [""] * (10 - len(want))
    got = [g.words(1 + 6 * i) for i in range(10)]
    say(f"the whole reading: {got}", got == want)
    say("its last lines", [g.words(65), g.words(73)] == data.LIST)
    if again:                                           # look at one again, and come back to the same line
        n = rng.randrange(len(took))
        while g.z("lsel") != n:
            g.press(rng.choice("UD"))
        g.press(fire=True)
        g.until(lambda: g.z("room") == 1 and g.z("cstep") == 4)
        card_page(g, places[n], took[n], say)
        g.press(fire=True)
        g.until(there)
        say("back to the same line", g.z("lsel") == n)
    lit = lambda: [g.z("zc", z) == 0x0E for z in (21, 22)]
    way = rng.choice("UD")
    while g.z("lsel") != len(took):
        g.press(way)
    g.frame()
    say("the phone's line is lit", lit() == [True, False])
    g.press(fire=True)
    coded(g, spread, took, say)
    g.press(fire=True)
    g.until(there)
    say("the code goes back to its line", g.z("lsel") == len(took) and [g.words(1 + 6 * i) for i in range(10)] == want)
    g.press("D")
    g.frame()
    say("the last line is lit", lit() == [False, True] and g.z("lsel") == len(took) + 1)
    g.press("D")
    say("and down from it is the first", g.z("lsel") == 0)
    g.press("U")
    g.press(fire=True)
    g.ready()
    say("shuffle again", g.z("state") == 0 and not g.z("gone") and not g.z("place"))


def coded(g, spread, took, say):
    """The code for a phone: every square of it."""
    g.until(lambda: g.z("room") == 3 and not g.z("clearing") and g.z("qready") and g.z("qstep") == g.sym["QS_DONE"], 120)
    n, text = qr.SIZES[qr.VERSION][0], qr.number_of(spread, took)
    say(f"the code for {text}", bytes(g.m.e3ram[g.sym["RAM_QR"]][:6 * n]) == bytes(qr.picture(qr.VERSION, qr.arcanon(text))))
    g.frames(3)


def codes(seed):
    """Any reading at all, put in the cartridge's hands, those of the 56 cards to come too; and every way out."""
    g, bad, rng = Game(ROM, SYM), [], random.Random(seed)
    say = lambda what, ok: ok or bad.append(what)
    g.ready()
    needs, took = ("QrCopy", "QrDigits", "QrBits", "QrByte"), {}
    at, step, now = {g.sym[k] & 0xFFFF: k for k in needs}, g.m.step, []

    def timing():
        m = g.m
        if not now and m.pc in at and g.z("room") == 3:
            now.extend((at[m.pc], m.clk, m.sp))
        step()
        if now and m.sp > now[2]:
            took[now[0]] = max(took.get(now[0], 0), m.clk - now[1])
            now.clear()
    g.m.step = timing
    poke = lambda name, *v: [g.m.ram.__setitem__((g.sym[name] & 0x7F) + i, b) for i, b in enumerate(v)]
    for i in range(24):
        g.n = 100
        spread = rng.randrange(4)
        hand = [2 * c + rng.randrange(2) for c in rng.sample(range(22 if i % 6 == 5 else 78), 5)] if i else [155, 154, 0, 1, 100]
        poke("spread", spread)
        poke("took", *hand)
        poke("nextroom", 3)
        g.until(lambda: g.z("nextroom") == 0xFF)        # the last code has gone
        if i % 6 == 5:                                  # out before it is finished, and in again
            g.until(lambda: g.z("room") == 3 and not g.z("clearing"))
            g.frames(rng.randrange(30))
            g.press(fire=True)
            g.until(lambda: g.z("room") == 2 and not g.z("clearing"))
            poke("nextroom", 3)
            g.until(lambda: g.z("nextroom") == 0xFF)
        coded(g, spread, hand[:len(R.SPREADS[spread][1])], say)
        if i % 3 == 0:
            g.press(**{("select", "reset")[i // 3 % 2]: True})
            g.ready()
            say("RESET and SELECT start again", g.z("state") == 0 and not g.z("gone") and not g.z("place") and not g.z("review"))
    out = [(not bad, f"24 codes for a phone, any of 78 cards {bad[:3]}")]
    at_ = g.sym["SL_QR"] * 2048 + (g.sym["QrNeed"] & 0x7FF)
    ask = dict(zip(("QrCopy", "", "QrDigits", "QrBits", "QrByte"), g.rom[at_:at_ + 5]))
    out += [(took[k] <= (ask[k] - 1) * 64, f"{k} takes {took[k]} cycles at most, and asks for {ask[k] * 64}") for k in needs]
    g.finish(out)
    return out


def standard():
    """tools/qr.py against another maker of QR codes, if this computer has it."""
    try:
        import qrcode
        from qrcode.util import MODE_8BIT_BYTE, MODE_ALPHA_NUM, MODE_NUMBER, QRData
    except ImportError:
        return [(True, "the codes were not compared with the qrcode library's: it is not here")]
    ok, rng = True, random.Random(1)
    for _ in range(60):
        text = qr.number_of(rng.randrange(4), [rng.randrange(156) for _ in range(rng.choice((1, 3, 5)))])
        q = qrcode.QRCode(qr.VERSION, qrcode.constants.ERROR_CORRECT_M, border=0, mask_pattern=qr.MASK)
        for part, mode in ((qr.SITE, MODE_ALPHA_NUM), ("#", MODE_8BIT_BYTE), (text, MODE_NUMBER)):
            q.add_data(QRData(part.encode(), mode))
        q.make(fit=False)
        ok &= [[bool(v) for v in r] for r in q.get_matrix()] == qr.arcanon(text)
    return [(ok, "60 codes from tools/qr.py are the qrcode library's, square for square")]


def fives(part):
    """Every card, both ways up, in every place of five: 44 readings, shared between eleven."""
    g, out, rng = Game(ROM, SYM), [], random.Random(part)
    for r in range(part, 44, 11):
        one_reading(g, 2, rng, out, deck=[(r + 2 * p) % 44 for p in range(6)], again=r % 4 == 0)
    g.finish(out)
    return out


def others(part):
    """The other spreads, as the cartridge deals them; and every answer to yes or no."""
    g, out, rng = Game(ROM, SYM), [], random.Random(100 + part)
    if part:
        for r in range(4):
            ways = r * 2 + part - 1
            one_reading(g, 3, rng, out, deck=[2 * (3 * r + p) + (ways >> p & 1) for p in range(6)])
    else:
        for spread in (0, 1, 3, 1, 0, 2):
            one_reading(g, spread, rng, out)
        for room in (0, 1, 2):                          # RESET starts again from anywhere
            g.shuffle(9)
            g.press(fire=True)
            if room:
                g.until(lambda: g.z("room") == 1 and g.z("cstep") == 4)
            if room == 2:
                while g.z("room") != 2:
                    g.press(fire=True)
                    if g.z("room") == 0 and g.z("nextroom") == 0xFF and not g.z("clearing"):
                        g.ready()
            g.press(reset=True)
            g.ready()
            out.append((g.z("state") == 0 and not g.z("gone") and not g.z("place"), f"RESET in room {room} starts again"))
    g.finish(out)
    return out


def fair(seed):
    """The cartridge's own deal, over and over from wherever the dice are."""
    g = Game(ROM, SYM)
    g.ready()
    m, z = g.m, lambda n: g.sym[n] & 0x7F
    rng = random.Random(seed)
    for i in range(4):
        m.ram[z("rnd") + i] = rng.randrange(1, 256)
    seen, pairs, twice = [[0] * 44 for _ in range(6)], {}, 0
    halt = 0xFFF0
    for _ in range(1500):
        m.ram[z("deal")] = 0
        while m.ram[z("deal")] < 6:
            for name in ("Rand", "TaDeal"):             # a frame's worth
                m.push((halt - 1) >> 8)
                m.push((halt - 1) & 0xFF)
                m.e3slice, m.e3bank = 0, None
                m.pc = g.sym[name]
                while m.pc != halt:
                    m.step()
        d = [m.ram[z("deck") + i] for i in range(6)]
        twice += len({c >> 1 for c in d}) != 6
        for i, c in enumerate(d):
            seen[i][c] += 1
        for a, b in zip(d, d[1:]):
            pairs[a >> 1, b >> 1] = pairs.get((a >> 1, b >> 1), 0) + 1
    return seen, pairs, twice


def anyhow(seed):
    """Buttons and stick at random."""
    g, rng, out = Game(ROM, SYM), random.Random(seed), []
    rooms = set()
    while g.n < 4000:
        stick, fire = rng.choice(["", "", "L", "R", "U", "D"]), rng.random() < .5
        sel, res = rng.random() < .03, rng.random() < .01
        for _ in range(rng.choice([1, 2, 5, 20])):
            g.frame(stick, fire, res, sel)
        rooms.add(g.z("room"))
    out.append((True, f"buttons at random, {seed}: rooms {sorted(rooms)}"))
    g.finish(out)
    return out


if __name__ == "__main__":
    results = []
    with ProcessPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as pool:
        fairs = [pool.submit(fair, s) for s in range(8)]        # the longest first
        plays = [pool.submit(fives, p) for p in range(11)] + [pool.submit(others, p) for p in range(3)]
        wild = [pool.submit(anyhow, s) for s in range(4)]
        made = [pool.submit(standard)] + [pool.submit(codes, s) for s in range(3)]
        for t in plays + made + wild:
            results += t.result()
        seen, pairs, twice = [[0] * 44 for _ in range(6)], {}, 0
        for f in fairs:
            s, o, w = f.result()
            seen = [[a + b for a, b in zip(x, y)] for x, y in zip(seen, s)]
            twice += w
            for k, v in o.items():
                pairs[k] = pairs.get(k, 0) + v
    n = sum(seen[0])
    results.append((not twice, f"{n} shuffles: never the same card twice"))
    chi = sum((v - n / 44) ** 2 / (n / 44) for row in seen for v in row)
    results.append((chi < 333, f"every card, either way up, in every place: chi-square {chi:.0f} (258 is typical, over 333 would be 1 in 1,000)"))
    e = 5 * n / 462
    chi = sum((pairs.get((a, b), 0) - e) ** 2 / e for a in range(22) for b in range(22) if a != b)
    results.append((chi < 562, f"every card beside every other: chi-square {chi:.0f} (461 is typical, over 562 would be 1 in 1,000)"))
    report(results)
