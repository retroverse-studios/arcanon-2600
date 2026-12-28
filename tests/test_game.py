"""Check the cartridge against tools/cards.py, tools/readings.py and tools/data.py.

    python3 tests/test_game.py          (after make)

Drives the ROM with the joystick in the kit's cycle-exact 6507. All 78 cards
are turned over, both ways up, in all five places of the five-card spread, and
every dot, ink and paper is compared with the drawing, and every word with the
readings. The other spreads, the answers to yes or no, and the page with the
whole reading are played through too, and the reader's last words are compared
with tools/reader.py.  The shuffle is copied in C, in fair.c. The
cartridge's own is compared with it over 6,000 hands, and the copy is run 120
million times, to see that every card is as likely in every place and beside
every other. The title is compared with its drawing, dot for dot, as the eyes and the
tail move. The QR code is made for readings of any cards, and every square compared with
tools/qr.py, which is compared with another QR maker. Then buttons at random, and the
checks every kit cartridge owes: every frame 262 lines, no stray read or
write, the stack clear.
"""
import os, random, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
import cards, data, pack, qr, reader, title # noqa: E402, E401
import readings as R                # noqa: E402
from font import G, uncells         # noqa: E402

ROM, SYM = (os.path.join(ROOT, "build", "arcanon." + e) for e in ("bin", "sym"))
GLYPH = {tuple(rows): ch for ch, rows in G.items()}
DECK = [f() for f in pack.DECK]
MANY = (44, 156)                        # cards, either way up, in each pack
MODEL = os.path.join(ROOT, "build", "fair")
HANDS, DEALS = 750, 30_000_000


class Game(Lab):
    begun = False

    def until(self, what, limit=400):
        for _ in range(limit):
            if what():
                return
            self.frame()
        raise AssertionError("never happened")

    def ready(self):
        if not self.begun:                              # power on: the title first
            self.begun = True
            self.until(lambda: self.z("room") == 4)
        if self.z("room") == 4:
            self.until(lambda: not self.z("clearing") and not self.z("icols"))
            self.press(fire=True)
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


def one_reading(g, spread, rng, out, deck=None, again=True, all_=None):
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
    all_ = rng.randrange(2) if all_ is None else all_
    g.press("DU"[all_])                                 # the 22, or all 78
    g.ready()
    say("the pack's words", g.z("pack") == all_ and (g.words(65), g.words(73)) == (name, data.TABLE[("SAY_PACK", "SAY_ALL")[all_]]))
    for _ in range(rng.randrange(8, 30)):
        g.frame(fire=True)
    say("the shuffle's words", (g.words(65), g.words(73)) == (data.TABLE["SAY_ASK" if spread == 3 else "SAY_THINK"], data.TABLE["SAY_LET"]))
    g.until(lambda: g.z("state") == 3)
    g.ready()
    if deck:
        for i, c in enumerate(deck):
            g.m.ram[(g.sym["deck"] & 0x7F) + i] = c
    on = [g.z("deck", i) for i in range(6)]
    say(f"six different cards: {on}", len({c >> 1 for c in on}) == 6 and max(on) < (156 if deck else MANY[all_]))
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
    voice = g.z("voice")
    if spread in R.READER:
        reader_page(g, took, say, voice=voice, slow=rng.random() < .3)
        for way in rng.choice(("", "R", "L", "RR", "LLL", "RL")):       # ask another, who has the same cards
            voice = (voice + (1 if way == "R" else -1)) % 3
            g.press(way)
            say("another reader", g.z("voice") == voice)
            reader_page(g, took, say, voice=voice)
        g.press(fire=True)
    list_page(g, spread, took, rng, say, again, voice)
    out.append((not bad, f"{name} {[cards_name(c) for c in took]}" + (f": WRONG {bad[:4]}" if bad else "")))
    return took


def reader_page(g, took, say, slow=False, voice=0):
    """What the reader makes of them all: said a piece at a time, or all at once when fire is pressed."""
    g.until(lambda: g.z("room") == 5 and not g.z("clearing") and g.z("nextroom") == 0xFF)
    rows, want, n = (1, 10, 16, 25, 31, 40, 46, 52, 58, 65, 73), reader.page(took, voice), g.n
    if slow:
        g.until(lambda: g.z("rsay") == 2)
        say("hello comes first", [g.words(r) for r in rows] == want[:1] + [""] * 10)
        g.until(lambda: g.z("rsay") == 22, 800)
        say(f"in its own time: {g.n - n} frames", 500 < g.n - n < 650)
    else:
        g.press(fire=True)
        g.until(lambda: g.z("rsay") == 22, 60)
    got = [g.words(r) for r in rows]
    say(f"the reader says {got}, not {want}", got == want)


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


def list_page(g, spread, took, rng, say, again, voice):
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
    lit = lambda: [g.z("zc", z) == 0x1C for z in (21, 22)]
    way = rng.choice("UD")
    while g.z("lsel") != len(took):
        g.press(way)
    g.frame()
    say("the phone's line is lit", lit() == [True, False])
    g.press(fire=True)
    coded(g, spread, took, say, voice)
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


def coded(g, spread, took, say, voice):
    """The code for a phone: every square of it."""
    g.until(lambda: g.z("room") == 3 and not g.z("clearing") and g.z("qready") and g.z("qstep") == g.sym["QS_DONE"], 120)
    n, text = qr.SIZES[qr.VERSION][0], qr.number_of(spread, took, voice)
    say(f"the code for {text}", bytes(g.m.e3ram[g.sym["RAM_QR"]][:6 * n]) == bytes(qr.picture(qr.VERSION, qr.arcanon(text))))
    g.frames(3)


def codes(seed):
    """Any reading at all, put in the cartridge's hands; and every way out."""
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
    for i in range(24):
        g.n = 100
        spread = rng.randrange(5)
        hand = [2 * c + rng.randrange(2) for c in rng.sample(range(22 if i % 6 == 5 else 78), 5)] if i else [155, 154, 0, 1, 100]
        poke(g, "spread", spread)
        poke(g, "voice", i % 3)
        poke(g, "took", *hand)
        poke(g, "nextroom", 3)
        g.until(lambda: g.z("nextroom") == 0xFF)        # the last code has gone
        if i % 6 == 5:                                  # out before it is finished, and in again
            g.until(lambda: g.z("room") == 3 and not g.z("clearing"))
            g.frames(rng.randrange(30))
            g.press(fire=True)
            g.until(lambda: g.z("room") == 2 and not g.z("clearing"))
            poke(g, "nextroom", 3)
            g.until(lambda: g.z("nextroom") == 0xFF)
        coded(g, spread, hand[:len(R.SPREADS[spread][1])], say, i % 3)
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


def poke(g, name, *v):
    for i, b in enumerate(v):
        g.m.ram[(g.sym[name] & 0x7F) + i] = b


def any_hand(rng):
    """Three or five cards: from the whole pack, or part of it, turned or not."""
    first, last = rng.choice(((0, 22), (0, 78), (22, 78), (0, 78), (22, 36), (50, 64)))
    turned = rng.choice((0, .5, .5, .5, 1))
    return [2 * c + (rng.random() < turned) for c in rng.sample(range(first, last), rng.choice((3, 5)))]


def telling():
    """Hands that between them bring out everything the reader can say, and every card they can add up to.
    That is all of the 22 but the Magician: three cards come to 2 at least, and no two digits here add up to 1."""
    rng, left = random.Random(9), {(k, v) for k, n in enumerate((4, 40, 30, 22)) for v in range(n)} - {(3, 1)}
    hands = [[0, 44, 72], [0, 2, 44]]                   # the Fool and two aces, and the Fool, the Magician and an ace: 2
    for h in hands:
        left -= set(enumerate(reader.sums_up(h)))
    for _ in range(200_000):
        if not left:
            return hands
        h = any_hand(rng)
        new = left & set(enumerate(reader.sums_up(h)))
        if new:
            hands.append(h)
            left -= new
    raise AssertionError(f"the reader never says {sorted(left)}")


def readers(part):
    """The reader, for those hands and any others, put in the cartridge's hands."""
    g, bad, rng = Game(ROM, SYM), [], random.Random(part)
    say = lambda what, ok: ok or bad.append(what)
    g.ready()
    must = [(h, v) for v in range(3) for h in telling()][part::8]
    for hand, voice in must + [(any_hand(rng), rng.randrange(3)) for _ in range(70 - len(must))]:
        g.n = 100
        poke(g, "spread", 2 if len(hand) == 5 else rng.choice((1, 4)))
        poke(g, "took", *hand)
        poke(g, "voice", voice)
        poke(g, "nextroom", 5)
        g.until(lambda: g.z("nextroom") == 0xFF)
        reader_page(g, hand, say, voice=voice)
    g.press(**{("select", "reset")[part % 2]: True})
    g.ready()
    say("RESET and SELECT shuffle again", g.z("state") == 0 and not g.z("gone") and not g.z("place"))
    out = [(not bad, f"the reader is tools/reader.py's, for 70 hands, {len(must)} of them picked to bring out every line of all three readers {bad[:2]}")]
    g.finish(out)
    return out


def pasts(part):
    """Every card's line about the past, both ways up."""
    g, bad, place = Game(ROM, SYM), [], "PAST"
    say = lambda what, ok: ok or bad.append(what)
    g.ready()
    for c in range(part, 156, 4):
        g.n = 100
        for name, v in (("spread", 4), ("took", c), ("pick", c), ("at", 0), ("place", 1), ("review", 1), ("nextroom", 1)):
            poke(g, name, v)
        g.until(lambda: g.z("nextroom") == 0xFF)
        g.until(lambda: g.z("room") == 1 and not g.z("clearing") and g.z("cstep") == 4)
        card_page(g, place, c, say)
    out = [(not bad, f"39 cards in the past {bad[:2]}")]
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
        text = qr.number_of(rng.randrange(5), [rng.randrange(156) for _ in range(rng.choice((1, 3, 5)))], rng.randrange(3))
        q = qrcode.QRCode(qr.VERSION, qrcode.constants.ERROR_CORRECT_M, border=0, mask_pattern=qr.MASK)
        for part, mode in ((qr.SITE, MODE_ALPHA_NUM), ("#", MODE_8BIT_BYTE), (text, MODE_NUMBER)):
            q.add_data(QRData(part.encode(), mode))
        q.make(fit=False)
        ok &= [[bool(v) for v in r] for r in q.get_matrix()] == qr.arcanon(text)
    return [(ok, "60 codes from tools/qr.py are the qrcode library's, square for square")]


def fives(part):
    """Every card, both ways up, in every place of five: 156 readings, shared between 26."""
    g, out, rng = Game(ROM, SYM), [], random.Random(part)
    for r in range(part, 156, 26):
        one_reading(g, 2, rng, out, deck=[(r + 2 * p) % 156 for p in range(6)], again=r % 4 == 0)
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
        for n, spread in enumerate((0, 1, 4, 3, 4, 2)):
            one_reading(g, spread, rng, out, all_=n % 2)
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


def dealt(part):
    """More as the cartridge deals them, for the spreads the reader sums up."""
    g, out, rng = Game(ROM, SYM), [], random.Random(200 + part)
    for n, spread in enumerate((4, 1, 2, 4)):
        one_reading(g, spread, rng, out, all_=(n + part) % 2)
    g.finish(out)
    return out


def opening(part):
    """The title, as it is drawn, with every look and wag; and the way in and back."""
    g, out = Game(ROM, SYM), []
    g.begun = True
    g.until(lambda: g.z("room") == 4 and not g.z("clearing"))
    how = (dict(fire=True), dict(select=True), dict(reset=True))[part]
    dots = {(e, t): {(x, y) for y, r in enumerate(title.scene(data.name(), e, t)) for x, v in enumerate(r) if v and y < 64} for e in range(4) for t in (0, 1)}
    settled = lambda: not g.z("icols") and not g.z("ihalf") and not g.z("ibits")
    g.until(lambda: settled() and g.z("iris") == 23)
    seen, words, bad = set(), [], []
    while g.n < (1250 if not part else 0):
        g.frame()
        if settled():
            now = g.z("ieye"), g.z("itail")
            if {d for d in g.picture() if d[1] < 64} != dots[now]:
                bad.append((g.n, now))
            seen.add(now)
            if [g.words(65)] != words[-1:]:
                words.append(g.words(65))
            if g.words(73) != title.FIRE:
                bad.append(g.words(73))
    if not part:
        out.append((not bad and len(seen) >= 6 and {e for e, _ in seen} == set(range(4)), f"the title is its drawing, {len(seen)} ways {bad[:3]}"))
        out.append((sorted(set(words)) == sorted(title.SAY), f"and says {words}"))
        out.append(([g.z("zc", i) for i in range(23) if i != 21] == title.HUE[:21] + title.HUE[22:], "in its own colours"))
    at, ok = 0, True
    for way in "RRRLLRR"[part:]:                        # left and right: who reads
        g.press(way)
        at = (at + (1 if way == "R" else -1)) % 3
        g.until(settled)
        ok &= g.z("voice") == at and (g.words(65), g.words(73)) == (title.READERS[at], title.FIRE)
        g.frames(5)
    out.append((ok and g.z("room") == 4, "left and right choose the reader"))
    g.until(lambda: g.words(65) == title.SAY[0], 260)   # and then the lines take turns again
    g.press(**how)
    g.until(lambda: g.z("room") == 0 and not g.z("clearing"))
    out.append((g.z("voice") == at, "who is still there at the table"))
    g.ready()
    out.append((g.z("state") == 0, f"{list(how)[0]} goes to the table"))
    turns = set()
    n = g.n
    while g.z("room") == 0 and g.n < n + 8000:      # nothing touched: the title comes back
        g.frame()
        if g.z("state") == 0 and not g.z("thalf") and not g.z("tcols") and g.z("room") == 0 and not g.z("clearing"):
            turns.add(g.words(73))
    out.append((g.z("room") == 4 and 7000 < g.n - n < 7400, f"left alone, the title comes back after {(g.n - n) / 60:.0f} seconds"))
    out.append((turns == {data.TABLE["SAY_HOLD"], data.TABLE["SAY_PACK"]}, f"and until then the table says {sorted(turns)}"))
    g.until(lambda: g.z("room") == 4 and not g.z("clearing") and not g.z("icols"))
    g.finish(out)
    return out


def model(*args):
    """tests/fair.c: the dice and the deal again, fast."""
    return subprocess.run([MODEL, *map(str, args)], check=True, capture_output=True, text=True).stdout


def fair(seed):
    """The cartridge's own deal, over and over from wherever the dice are, against the model, hand for hand.
    Even seeds: the 22. Odd: all 78. Half with two draws a frame, as it mostly does, and half with one."""
    g = Game(ROM, SYM)
    g.ready()
    m, z = g.m, lambda n: g.sym[n] & 0x7F
    rng = random.Random(seed)
    dice, draws, n, ok = rng.randrange(1, 1 << 32), 1 + seed // 2 % 2, (22, 78)[seed % 2], 0
    for i in range(4):
        m.ram[z("rnd") + i] = dice >> 8 * i & 255
    m.ram[z("pack")] = seed % 2
    halt = 0xFFF0
    want = [[int(v) for v in ln.split()] for ln in model("hands", n, draws, HANDS, dice).splitlines()]
    for hand in want:
        m.ram[z("deal")] = 0
        while m.ram[z("deal")] < 6:
            for name in ("Rand", "TaDeal", "TaDeal")[:1 + draws]:       # a frame's worth
                if m.ram[z("deal")] == 6:
                    break
                m.push((halt - 1) >> 8)
                m.push((halt - 1) & 0xFF)
                m.e3slice, m.e3bank = 0, None
                m.pc = g.sym[name]
                while m.pc != halt:
                    m.step()
        ok += [m.ram[z("deck") + i] for i in range(6)] == hand
    return [(ok == len(want) == HANDS, f"{n} cards, {draws} drawn a frame: {ok} of {HANDS} hands are the model's")]


def even(job):
    """The model, 30 million times: is every card as likely in every place, and beside every other?"""
    n, draws, dice = job
    x, a, y, b = map(float, model("stats", n, draws, DEALS, dice).split())
    out = []
    for what, chi, free in (("every card, either way up, in every place", x, a), ("every card beside every other", y, b)):
        most = free * (1 - 2 / (9 * free) + 3.72 * (2 / (9 * free)) ** .5) ** 3     # the usual rule for many degrees of freedom
        out.append((chi < most, f"{n} cards, {draws} drawn a frame, {DEALS:,} shuffles, {what}: chi-square {chi:.0f} ({free:.0f} is typical, over {most:.0f} would be 1 in 10,000)"))
    return out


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
        fairs = [pool.submit(even, (n, d, 0x5A17C3E9 + 97 * d + n)) for n in (22, 78) for d in (1, 2)] + [pool.submit(fair, s) for s in range(8)]
        plays = [pool.submit(fives, p) for p in range(26)] + [pool.submit(others, p) for p in range(3)]
        plays += [pool.submit(opening, p) for p in range(3)] + [pool.submit(pasts, p) for p in range(4)] + [pool.submit(dealt, p) for p in range(2)]
        tells = [pool.submit(readers, s) for s in range(8)]
        wild = [pool.submit(anyhow, s) for s in range(4)]
        made = [pool.submit(standard)] + [pool.submit(codes, s) for s in range(3)]
        for t in plays + made + wild + tells + fairs:
            try:
                results += t.result()
            except Exception as e:                      # one part that breaks does not lose the others
                results.append((False, f"a part stopped: {e!r}"))
    report(results)
