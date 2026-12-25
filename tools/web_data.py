"""What the web page needs to give the cartridge's own readings: site/report/data.js.

    python3 tools/web_data.py site/report/data.js
    python3 tools/web_data.py --cases 300           readings and what is right for them, for tests/test_report.mjs

The words are the cartridge's, from the file it is built from. It has only
capitals; the page has small letters too.
"""
import json, random, re, sys

import qr, reader
import readings as R

SPREADS = ["One card for today", "Three cards", "Five cards", "Yes or no", "Past, present, future"]
assert len(SPREADS) == len(R.SPREADS)
CARDS = R.readings()


def small(text):
    """A capital at the start of each sentence, and for I."""
    t = re.sub(r"\bi\b", "I", text.lower())
    t = re.sub(r"\b(in|on|until) (may|march|monday)\b", lambda m: f"{m[1]} {m[2].title()}", t)
    return re.sub(r"(^|[.?!] )([a-z])", lambda m: m[1] + m[2].upper(), t)


def titled(name):
    return name.title().replace(" Of ", " of ")


def data():
    return {
        "spreads": [{"name": n, "places": [R.PLACE.index(p) for p in places]} for n, (_, places) in zip(SPREADS, R.SPREADS)],
        # a place's name, with its card the right way up and upside down, and which of a card's readings it takes
        "places": [[[small(R.PLACES[p][1] if R.U in t else t), k] for t, k in zip(R.PLACES[p][1:], R.KIND[p])] for p in R.PLACE],
        "cards": [titled(n) for n in CARDS],
        "words": [[[small(" ".join(pair)) for pair in way] for way in ways] for ways in CARDS.values()],
        "order": R.ORDER,
        "reader": {"for": R.READER, "voices": [{"name": small(n), "hello": [small(t).rstrip(".") for t in v["hello"]], "adds": small(v["adds"]),
                                                "first": [small(" ".join(p)) for p in v["first"]], "second": [small(" ".join(p)) for p in v["second"]]}
                                               for n, v in zip(reader.VOICES, reader.SAYS)]},
        "verdicts": [". ".join(small(t) for t in v if t) + "." for v in R.VERDICT],
    }


def cases(n):
    rng, out = random.Random(5), []
    names = list(CARDS)
    for i in range(n):
        s = i % len(R.SPREADS)
        places = R.SPREADS[s][1]
        took = [2 * c + rng.randrange(2) for c in rng.sample(range(*((0, 22), (0, 78), (22, 78), (0, 78))[i // 5 % 4]), len(places))]
        voice = i // 7 % 3
        out.append({"link": qr.number_of(s, took, voice), "voice": voice, "names": [titled(names[c >> 1]) for c in took], "down": [c & 1 for c in took],
                    "words": [" ".join(R.reading(names[c >> 1], c & 1, p)) for p, c in zip(places, took)],
                    "answer": " ".join(t for t in R.VERDICT[sum(not c & 1 for c in took)] if t) if s == 3 else "",
                    "reader": " ".join(reader.page(took, voice)[:-2]) if s in R.READER else ""})
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--cases":
        print(json.dumps(cases(int(sys.argv[2]))))
    else:
        with open(sys.argv[1], "w") as f:
            f.write("// Made by tools/web_data.py from the cartridge's own words. Do not edit.\nexport default "
                    + json.dumps(data(), ensure_ascii=False, indent=0) + ";\n")
