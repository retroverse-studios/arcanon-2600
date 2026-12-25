# ARCANON

A tarot toy for the Atari 2600. Shuffle, pick a card, and turn it over.

The shuffle is fair. The meaning belongs to the tradition, and there is no scientific evidence that tarot works. It is for fun, and nothing here predicts anything.

**Status, 2026-12-25:** a first piece, to judge the look. Three cards are drawn, the Fool, the Moon and Death, and each can come up either way.

## To play

`stella -bs 3E downloads/arcanon.bin`. It is a 32K cartridge of type 3E.

- **Hold fire** (Space in Stella) to shuffle, and let go to stop.
- **Left and right** choose a card.
- **Fire** turns it over, and fire again goes back to the table.

## To build

Needs dasm, Python 3.11 or later, and Pillow. `make` builds it and `make test` checks it. `python3 tools/cards.py OUT.png` draws the cards as a television shows them.

[`BRIEF.md`](BRIEF.md) says what is planned, and [`JOURNAL.md`](JOURNAL.md) how it came about.

## Earlier work

ARCANON has none of these programs' code, words or pictures. They came first.

- **Tarot Card**, Tony Austin, English Software Company, 1983, for the [Atari 400 and 800 computers](https://www.atarimania.com/game-atari-400-800-xl-xe-tarot-card_5286.html).
- **Tarot**, 1983, for the [Timex Sinclair 1000](https://timexsinclair.com/computer_media/tarot): 78 cards, with pictures for the 22 famous ones.
- **tarot**, by Tursi, once a bulletin board game, for the [TI-99/4A, ColecoVision and MS-DOS](https://harmlesslion.com/software/tarot).
- **The cards themselves.** The scenes follow the old ones, above all Pamela Colman Smith's, drawn for A. E. Waite's deck of 1909. The drawings here are new.

It is the third of a set, after [NUMERON](https://numeron-2600.retroverse.studio/) and [ASTRON](https://astron-2600.retroverse.studio/). More at [2600.retroverse.studio](https://2600.retroverse.studio/).

## Who made this, and how

ARCANON is made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts, and how the work is checked.
