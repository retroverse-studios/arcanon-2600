# How AI was used

ARCANON is made with the help of generative AI models. This page says what they did, what I did, and how the work is checked. It covers the work up to 2026-12-28: the cards, the title screen, a page about how it works, the spreads, the readings, the QR code, the web page and the manual.

## What generative AI models did

- **The brief.** Suggested the shuffle, the fan of cards, the upside-down cards and the name, and wrote [`BRIEF.md`](BRIEF.md).
- **The code.** Wrote the program and the display that draws a card.
- **The spreads.** Chose the places in each, the way yes or no is answered, how the reader sums up a table, and what the three readers are like.
- **The code for a phone.** Fitted ASTRON's routine that makes a QR code on the console to this cartridge, and wrote the web page that shows, saves and prints a reading.
- **The pictures.** Drew the 78 cards, the title screen and the name, as shapes and dots in a Python program. An image model painted the Fool at the top of the web page and the one on the box: [`art/README.md`](art/README.md) has the words it was given.
- **The things to print.** Laid out the box, the labels, the posters and the pack of cards, with two programs.
- **The words.** Wrote the 780 readings, what each of the three readers says at the end, the web page, with its short history of tarot, and the documents here.
- **The manual.** Wrote it, and looked up its history in the sources it lists. Its pictures are the cartridge's own screens.
- **The trailer.** Wrote the script and planned how the cartridge is played in it, painted the Tower and Death with an image model, and made the music and the voice. The play is recorded from the cartridge. It was made with [Trailerwright](https://github.com/retroverse-studios/trailerwright).
- **The tests.** Wrote them, and ran them.

## What I did

I asked for a tarot cartridge to go with NUMERON and ASTRON, and for a better name than "tarot". I agreed to ARCANON, asked for the disclaimer, and asked for earlier programs to be credited. I approved the look of the first three cards. I asked for the player to think of a question and draw three to five cards to answer it, and for different layouts. I asked for a spread of past, present and future, and for the whole thing to feel like a visit to a reader. I asked whether the reader could be warmer or more mysterious, as a setting. I asked for a title screen, and for a choice of the 22 famous cards or all 78. I asked for a QR code at the end of a reading, as NUMERON and ASTRON have. I asked for a box, a label, a poster of the cards, and a pack to print and cut out. I asked for the web page to tell some of the history and to explain the major and minor arcana. I asked for a page about how it works in every Fortune Machine, the same in each, with a colour for each part, and for a code there that opens the manual on a phone. I asked for white words that tell you something and yellow ones for the stick and fire, the same on all five machines.

I have followed the Atari 2600 scene for years and I am not an expert on this machine. The people who worked out how to program it are.

## The song

*Leap, but Look First*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the cartridge's own readings and README, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## What AI did not make

- **The tools:** dasm, Stella and Python. The web page plays the cartridge with [6502.ts](https://github.com/6502ts/6502.ts), an emulator by Christian Speckner and contributors (MIT licence). [pandoc](https://pandoc.org/) turns the documents into pages. The lettering is Marcellus and Alegreya Sans, from Google Fonts.
- **The knowledge.** Six sprites side by side, 48 dots across, is a method 2600 programmers have used since the early 1980s.
- **The tarot.** The cards are centuries old, and the best-known pictures are Pamela Colman Smith's of 1909. The README lists earlier tarot programs.

## How the work is checked

- I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- `make test` runs the cartridge in a model of the console's processor and plays it with the joystick. It turns over all 78 cards, both ways up, in every place of the five-card spread, and compares every dot, colour and word with the drawings and the readings. It plays the other spreads through too, and compares the reader's last words with a Python version for 560 sets of cards, with every line of all three readers among them. A copy of the shuffle in C deals 120 million hands, to check that every card is as likely in every place and beside every other, and 6,000 of the cartridge's own hands are compared with it. It compares the title screen with its drawing as it moves. It makes the QR code for readings of any cards and compares every square with a Python version, which is compared with a well-known QR library. It presses buttons at random, and checks that every frame is 262 lines.
- It also compares the web page's words with the cartridge's on 2,000 readings, and tries the shelf that saves them.
- The Mac's own QR reader read the code from an emulator's screen for four of the five spreads.
- `tests/test_ink.py` presses buttons at random, reads the small words off the screen, and checks the colour of each line against one rule. The same test is on all five machines.
- `tests/test_how.py` goes to the page about how it works and back 18 times, and compares it with its words, dot by dot and colour by colour. It compares the code for the manual square by square, and a program that reads QR codes reads it.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/arcanon-2600/issues) or send a pull request.

## The project history

Commits that a model helped with carry a `Co-Authored-By` line. So far that is all of them.
