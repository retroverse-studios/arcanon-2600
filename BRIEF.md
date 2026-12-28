# ARCANON for the Atari 2600: brief

Written 2026-12-25. The third small cartridge, after NUMERON and ASTRON. Michael agreed to the name. Everything marked *proposed* is open.

## What it is

A tarot toy. Think of a question, shuffle, and turn over a card for each place in a spread. A birthday always gives the same answer, and a shuffle does not, so there is a reason to come back.

What is real here is the shuffle: every order is as likely as any other. The meaning belongs to the tradition. It is for fun, there is no scientific evidence that tarot works, and nothing here predicts anything.

There will be a web version too. The cartridge comes first, because its limits decide the pictures and the length of the words. *Proposed:* the web app grows out of its report page.

## A card

- 48 dots by 62 rows, two lines to a row, close to a real card's shape. Two lines of words go under it.
- Each row has an ink and a paper of its own. Nothing flickers.
- The six sprites side by side are the ink, the background is the paper, and a black playfield covers what is beside the card.
- A card is shown from the cartridge's RAM, so it can be turned over a row at a time, and drawn upside down from the same picture.
- A picture takes 512 bytes, four to a slice. All 78 and the back take 40K.

## Built, 2026-12-25

- All 78 cards, either way up, and a card back. Up and down on the table choose the whole pack or just the 22 famous cards. The minor cards show a scene, as Pamela Colman Smith's do, and each suit has a sky of its own.
- A title screen: the Fool looks over a fan of cards, and the dog wags its tail.
- Five spreads: one card, three, past, present and future, five, and yes or no. The player thinks of a question while the cards are shuffled, then picks a card for each place from six on the table.
- Past, present and future was left out at first, because it sounds like predicting. Michael asked for it, and its third card suggests something to do.
- A reading for every card in five kinds of place, either way up: 780, two lines each. The future is something to try, because no card says what will happen.
- The reader, after three cards or five: what most of them are, one remark, and the card they add up to. There are three to choose from, cheeky, warm and mysterious, on the title screen or when one has finished. A yes comes with a help and a no with a snag.
- The whole reading on one page, to look back over.
- SEND TO MY PHONE, at the end of a reading: a QR code to `arcanon-2600.retroverse.studio`, and a page there that shows the reading, takes the question, and saves, prints and archives it. The link is 16 digits: the spread, and three for each of five cards. It has room for all 78 cards, and the reader is in the first card's digits.
- The same page takes cards from a real pack.
- A box, labels, a poster of the 22 cards and one of all 78, and the pack itself to print and cut out, eight to a sheet.
- A page about how it works, behind down on the title, the same in every Fortune Machine, with a QR code behind it for the manual (2026-12-28).
- The cartridge is 128K, with 7 of its 64 slices empty. A Harmony Encore holds 512K. Whether the other flash cartridges run a 3E game of 128K is still to be tested, so the last 64K build, with the 22 cards, is kept in `downloads/`.

## Next, *proposed*

1. An options screen: upside-down cards on or off, and perhaps a second voice.

## Ideas from the newer programs, *proposed*

The README lists the programs. These are ideas only; the code and words will be ours.

On the cartridge:

- **The place changes the meaning** (Arcanite). Built.
- **Upside-down cards on or off** (Arcana Observatory, tarotAI). A line on the options screen.
- **Look through the pack**, one card at a time, without a reading (Arcana Observatory, TarotCaster).

On the report page and in the web app:

- **The link holds the whole reading** (thetarot.online). Built.
- **A note with each saved reading** (Psykeon, TarotCaster). Built, as the question that was asked.
- **Enter the cards from a real pack** (TarotCaster, Psykeon), and get ARCANON's words for them. Built.
- **Pick from a fan of all 78** (thetarot.online, Arcana Observatory).

For the full web app, a big ARCANON beside the big NUMERON and ASTRON (Michael, 2026-12-25), also *proposed*:

- **A painted deck** (Michael), made with an image model, beside the cartridge's own cards. The player picks which to use. It stays off the cartridge: 48 dots by 62 rows is too coarse for a painting. All 78 need one style and one palette, so a few cards come first as a trial.
- **Three kinds of reading, as ASTRON has.** Put together from fixed pieces; ready-made paragraphs that work offline; and, only for a player who brings their own key, one written live by a language model, with a plain note that the question and cards leave the computer.
- **Light, truth and shadow** for each card, as in NUMERON and ASTRON.
- **More layouts**, up to the ten-card Celtic Cross, which Michael wants saved for here, and a choice of old decks beside our own (Arcana Observatory, TarotCaster). Check the source of every scan first.
- **A page on each card**: its history, what is in the picture, and where the traditions disagree.
- **A printed report**, as both have.

Left out of the cartridge and its report page: readings written by a language model, which five of the six have. The words there are fixed, so the same cards always read the same.
