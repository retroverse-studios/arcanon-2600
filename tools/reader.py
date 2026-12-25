"""The reader's last words: what the cards say together.

    python3 tools/reader.py [HOW MANY]         checks that every line fits, and prints some

After the last card of the three- and five-card spreads the reader looks at the
whole table. First what most of the cards are: big ones, or one of the suits, or,
if they are all big, which part of the pack they come from. Then one more thing
that is worth a remark. Then the cards are added up, as readers do, to one of
the 22. src/reader.inc and site/report/reading.js follow the same rules.

There are three readers, who see the same things and say them differently. The
cheeky one's words are here, and the other two's in tools/reader_voices.py.
"""
import random, sys

import reader_voices
from font import cells

VOICES = ["CHEEKY", "WARM", "MYSTERIOUS"]

HELLO = ["LET ME SEE...", "NOW, ALL TOGETHER", "WELL, WELL", "HERE IS WHAT I SEE"]
ADDS, ASK, AGAIN = "IT ALL ADDS UP TO", "LEFT, RIGHT: ASK ANOTHER", "FIRE: ALL THE CARDS"

# Four ways to say each. More than half of the cards are:
MOST = {
    "BIG": """MORE BIG CARDS THAN / SMALL. THIS MATTERS
              THE BIG CARDS TURNED / UP. SO SHOULD YOU
              MOSTLY BIG CARDS. IT IS / NOT ABOUT LUNCH, THEN
              BIG CARDS, BIG STEPS. / TAKE THEM ONE BY ONE""",
    "WANDS": """MOSTLY WANDS. YOU / WANT TO BE DOING IT
                SO MANY STICKS. / SOMEBODY HAS PLANS
                WANDS, MOSTLY. THIS IS / ABOUT GETTING GOING
                WANDS AND MORE WANDS. / DO NOT CATCH FIRE""",
    "CUPS": """MOSTLY CUPS. YOUR / HEART IS DOING THIS
               CUPS AND MORE CUPS. / WHO IS IT ABOUT?
               SO MANY CUPS. THIS IS / A FEELING, NOT A FACT
               CUPS, MOSTLY. SOMEBODY / NEEDS A HUG. YOU?""",
    "SWORDS": """MOSTLY SWORDS. THIS / LIVES IN YOUR HEAD
                 SO MANY SWORDS. YOU / HAVE THOUGHT A LOT
                 SWORDS, MOSTLY. THERE / IS A TALK TO BE HAD
                 SWORDS AND SWORDS. / PUT ONE OF THEM DOWN""",
    "PENTACLES": """MOSTLY COINS. IT IS / ABOUT WORK, OR RENT
                    COINS AND MORE COINS. / COUNT THEM, THEN STOP
                    SO MANY COINS. THIS / ONE HAS A PRICE
                    COINS, MOSTLY. USE / YOUR HANDS FOR IT""",
    "NOTHING": """A BIT OF EVERYTHING. / YOU LEAD A FULL LIFE
                  ALL SORTS HERE. IT IS / NOT JUST ONE THING
                  THE CARDS DO NOT AGREE. / NEITHER DO YOU, YET
                  A MIXED TABLE. LOOK / FOR WHAT IS MISSING""",
    # all of them big: 0 to 7, 8 to 14 and 15 to 21, as many readers divide them
    "EARLY": """THESE ARE PEOPLE CARDS. / WHO ELSE IS IN THIS?
                MOSTLY EARLY CARDS. / IT IS JUST STARTING
                THE FRONT OF THE PACK. / IT IS EARLY YET
                THESE CARDS LOOK OUT / AT THE WORLD. GO OUT""",
    "MIDDLE": """THESE CARDS LOOK IN. / SO DOES THE ANSWER
                 MOSTLY MIDDLE CARDS. / THIS IS AN INSIDE JOB
                 THE QUIET CARDS CAME. / GIVE IT SOME TIME
                 THE MIDDLE OF THE PACK. / YOU ARE HALF WAY""",
    "LATE": """THESE ARE SKY CARDS. / IT IS BIGGER THAN YOU
               MOSTLY LATE CARDS. / THIS IS NEARLY RIPE
               THE BACK OF THE PACK. / SO FINISH IT
               BIG WEATHER IN THESE. / TAKE A COAT""",
    "ALL OVER": """FROM ALL OVER THE PACK. / IT IS A LONG STORY
                   A START, A MIDDLE AND / AN END. IN SOME ORDER
                   EARLY CARDS AND LATE / CARDS. IT ALL JOINS UP
                   OLD THINGS AND NEW / THINGS, AT ONE TABLE""",
}
# And the remark.
ALSO = {
    "ALL UP": """ALL THE RIGHT WAY UP. / NOTHING IS IN THE WAY
                 NOT ONE UPSIDE DOWN. / THEY ARE PLEASED
                 EVERY CARD IS UPRIGHT. / SO SIT UP
                 ALL OF THEM FACE YOU. / THAT IS A CLEAR TABLE""",
    "ALL DOWN": """ALL UPSIDE DOWN. WALK / ROUND IT AND LOOK
                   EVERY ONE ON ITS HEAD. / SO TRY THE OPPOSITE
                   NOT ONE THE RIGHT WAY / UP. WE BOTH NEED TEA
                   ALL UPSIDE DOWN. IT IS / ONLY STUCK, NOT LOST""",
    "DOWN": """MORE DOWN THAN UP. / SOMETHING IS STUCK
               MOST STAND ON THEIR / HEADS. LOOSEN YOUR GRIP
               MOSTLY UPSIDE DOWN. / THERE IS NO RUSH
               MORE THAN HALF ARE / TURNED. TURN WITH THEM""",
    "UP": """MOSTLY THE RIGHT WAY / UP. IT CAN MOVE
             MORE UP THAN DOWN. / YOU ARE NEARLY THERE
             NOT MUCH IS TURNED. / START WITH WHAT IS
             MOSTLY UPRIGHT. YOU / KNOW WHAT TO DO""",
    "FACES": """A LOT OF FACES HERE. / WHICH ONE IS YOU?
                THE TABLE IS CROWDED. / WHO GETS A SAY?
                PEOPLE, AND PEOPLE. / TALK TO ONE OF THEM
                SOMEBODY ELSE HAS A / VIEW. GO AND ASK""",
}
# Or two cards with the same number, from the ace to the ten.
NUMBERS = """ACES KEEP TURNING UP. / THIS IS A BEGINNING
             TWOS KEEP TURNING UP. / THERE IS A CHOICE IN IT
             THREES KEEP COMING UP. / YOU NEED SOME HELP
             FOURS KEEP TURNING UP. / A REST IS PART OF IT
             FIVES KEEP TURNING UP. / THERE IS A FIGHT IN IT
             SIXES KEEP TURNING UP. / IT IS EASING OFF
             SEVENS KEEP COMING UP. / HAVE A THINK FIRST
             EIGHTS KEEP COMING UP. / KEEP YOUR HANDS BUSY
             NINES KEEP TURNING UP. / ONE MORE PUSH
             TENS KEEP TURNING UP. / IT IS FULL. STOP ADDING"""


def pairs(text):
    return [tuple(s.strip() for s in ln.split("/")) for ln in text.split("\n")]


def voice(HELLO, ADDS, MOST, ALSO, NUMBERS):
    assert (list(MOST), list(ALSO)) == (list(globals()["MOST"]), list(globals()["ALSO"]))
    v = {"hello": HELLO, "adds": ADDS, "first": [p for t in MOST.values() for p in pairs(t)],
         "second": [p for t in ALSO.values() for p in pairs(t)] + pairs(NUMBERS)}
    assert [len(v[k]) for k in ("hello", "first", "second")] == [4, 40, 30]
    return v


SAYS = [voice(HELLO, ADDS, MOST, ALSO, NUMBERS), voice(**reader_voices.WARM), voice(**reader_voices.MYSTERIOUS)]


def adds_to(took):
    """The cards' numbers, a page 11 and a king 14, added; then the digits, until it is one of the 22. 22 is the Fool."""
    t = sum(c if c < 22 else (c - 22) % 14 + 1 for c in (v >> 1 for v in took))
    while t > 22:
        t = t // 10 + t % 10
    return t % 22


def sums_up(took):
    """took: each card times 2, and 1 more if it is upside down. Gives (hello, first, second, card): places in the lists above."""
    n, all_, cards_ = len(took), sum(took), [v >> 1 for v in took]
    suit = [0] * 5
    for c in cards_:
        suit[0 if c < 22 else 1 + (c - 22) // 14] += 1
    if suit[0] == n:
        part = [sum(lo <= c <= hi for c in cards_) for lo, hi in ((0, 7), (8, 14), (15, 21))]
        most = next((6 + i for i, v in enumerate(part) if 2 * v > n), 9)
    else:
        most = next((i for i, v in enumerate(suit) if 2 * v > n), 5)
    ranks = [(c - 22) % 14 for c in cards_ if c >= 22]
    twice = [r for i, r in enumerate(ranks) if r < 10 and r in ranks[:i]]
    down, also = sum(v & 1 for v in took), None
    if down in (0, n):
        also = int(down == n)
    elif sum(r >= 10 for r in ranks) > 1:
        also = 4
    elif twice:
        second = 20 + twice[-1]
    else:
        also = 2 if 2 * down > n else 3
    if also is not None:
        second = 4 * also + (all_ >> 2) % 4
    return (all_ >> 4) % 4, 4 * most + all_ % 4, second, adds_to(took)


def page(took, voice=0):
    """The eleven lines of the reader's page."""
    import readings as R
    (h, a, b, c), says = sums_up(took), SAYS[voice]
    name = list(R.readings())[c]
    return [says["hello"][h], *says["first"][a], *says["second"][b], says["adds"], name, *R.readings()[name][0][R.IS], ASK, AGAIN]


if __name__ == "__main__":
    for t in [ASK, AGAIN] + [t for v in SAYS for t in v["hello"] + [v["adds"]] + [t for p in v["first"] + v["second"] for t in p]]:
        if len(cells(t)) > 24:
            print("too long:", len(cells(t)), t)
    rng = random.Random(3)
    for i in range(int(sys.argv[1]) if len(sys.argv) > 1 else 0):
        print("\n".join(page([2 * c + rng.randrange(2) for c in rng.sample(range((22, 78)[i % 2]), (3, 5)[i // 2 % 2])], i % 3)), "\n")
