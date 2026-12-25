# ARCANON for the Atari 2600: brief

Written 2026-12-25. The third small cartridge, after NUMERON and ASTRON. Michael agreed to the name. Everything marked *proposed* is open.

## What it is

A tarot toy. Shuffle the cards, pick one, and turn it over. A birthday always gives the same answer, and a shuffle does not, so there is a reason to come back.

What is real here is the shuffle: every order is as likely as any other. The meaning belongs to the tradition. It is for fun, there is no scientific evidence that tarot works, and nothing here predicts anything.

There will be a web version too. The cartridge comes first, because its limits decide the pictures and the length of the words. *Proposed:* the web app grows out of its report page.

## A card

- 48 dots by 62 rows, two lines to a row, close to a real card's shape. Two lines of words go under it.
- Each row has an ink and a paper of its own. Nothing flickers.
- The six sprites side by side are the ink, the background is the paper, and a black playfield covers what is beside the card.
- A card is shown from the cartridge's RAM, so it can be turned over a row at a time, and drawn upside down from the same picture.
- A picture takes 512 bytes, four to a slice. All 22 famous cards would take 11K.

## Built, 2026-12-25

The table, with six cards face down: hold fire to shuffle, choose, turn over. The Fool, the Moon and Death, each either way up, and a card back. One line of words for each way.

## Next, *proposed*

1. The other 19 famous cards.
2. The 56 others, from four suits' designs, and the whole deck of 78 in the shuffle.
3. The readings, in two voices, kind and plain.
4. Three cards: the situation, the snag and a suggestion. Not past, present and future, which sounds like predicting.
5. A title screen, a QR code and a report page, a manual, a box and labels.

It will probably need 64K. That is a guess.

## Ideas from the newer programs, *proposed*

The README lists the programs. These are ideas only; the code and words will be ours.

On the cartridge:

- **The place changes the meaning.** The same card reads differently as the situation, the snag or the suggestion (Arcanite). On the cartridge, a few words for the place could lead into the card's own line. The web app has room for a line for each.
- **Upside-down cards on or off** (Arcana Observatory, tarotAI). A line on the options screen.
- **Look through the pack**, one card at a time, without a reading (Arcana Observatory, TarotCaster).

On the report page and in the web app:

- **The link holds the whole reading** (thetarot.online). NUMERON's and ASTRON's QR codes already work this way, so ARCANON's would carry the three cards and which way up they are.
- **A note with each saved reading** (Psykeon, TarotCaster). The older report pages save readings and archive them to a file, but have no notes.
- **Enter the cards from a real pack** (TarotCaster, Psykeon), and get ARCANON's words for them.
- **Pick from a fan of all 78** (thetarot.online, Arcana Observatory).

For the full web app, a big ARCANON beside the big NUMERON and ASTRON (Michael, 2026-12-25), also *proposed*:

- **Three kinds of reading, as ASTRON has.** Put together from fixed pieces; ready-made paragraphs that work offline; and, only for a player who brings their own key, one written live by a language model, with a plain note that the question and cards leave the computer.
- **Light, truth and shadow** for each card, as in NUMERON and ASTRON.
- **More layouts**, up to the ten-card Celtic Cross, and a choice of old decks beside our own (Arcana Observatory, TarotCaster). Check the source of every scan first.
- **A page on each card**: its history, what is in the picture, and where the traditions disagree.
- **A printed report**, as both have.

Left out of the cartridge and its report page: readings written by a language model, which five of the six have. The words there are fixed, so the same cards always read the same.
