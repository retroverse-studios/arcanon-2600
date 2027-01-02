# ARCANON: the journal

**The question, 2026-12-25.** With NUMERON and ASTRON made, Michael asked: "Do you think we could write a tarot app?", with a disclaimer that it is for fun and has no scientific support. He wanted "a better name than 'tarot'". The model suggested ARCANON, from arcana, the old word for the cards. A quick search found no app or game with that name. TAROTRON and ARCATRON were the others.

**Starting fresh.** Michael was happy to build on an old program if its licence allowed, or to start again, and asked for the old ones to be credited. A search found three: for the Atari 400 and 800, for the Timex Sinclair 1000, and for the TI-99/4A, ColecoVision and MS-DOS. No licence was found that would let the code be used, so none was, and they are in the README.

**Which first?** Michael asked if the web version should be. The model chose the cartridge: its limits decide how big a picture is and how long a line is, and a web page can take anything.

**The first piece.**

- The cards were drawn as shapes in Python at the console's own size before any of the program was written. In the first try the Fool was muddy, Death's hood ran into its skull, and the Moon's dog and wolf looked like giraffes. In the second they looked like elephants. In the end they were given the shape of the Fool's dog.
- Death's rose is not drawn. It is cut out of the black robe, and the sunset behind shows through.
- The program ran the first time it was built without errors.
- The shuffle was not fair. The dice were a 16-bit register, and the test, which shuffles 12,000 times, found some orders coming up more than others. A 32-bit one passed, and three million shuffles in a faster model agreed.

**Newer programs, 2026-12-25.** Michael sent a list of five open-source tarot programs, to be credited and looked over for ideas. All five exist, and a search for them turned up a sixth, Arcanite. Their licences would allow some reuse, but ARCANON needs lines short enough for a television and pictures 48 dots wide, so it takes ideas and no code. The ones worth having are in the brief: a card's place changes its meaning, upside-down cards can be turned off, the pack can be looked through, and the web app can take cards dealt from a real pack.

**The look agreed, and spreads, 2026-12-25.** Michael was happy with the first three cards. He asked for a reading: "they think of the question", then "draw 3-5 card to answer", and he recalled that there are different layouts. They are called spreads.

- **Nineteen more cards.** In the first try the Lovers looked like two vases, the Hanged Man could not be made out, Temperance was a tangle of arms, and Judgement was a muddle of angel and cloud. Those four were drawn again, each with fewer things in it. A row has one ink, so the High Priestess's pillars were cut short: at full height they turned the colour of her face half way up.
- **The question.** The words "think of your question" come up while fire is held, so the shuffle lasts as long as the thinking does.
- **The place changes the meaning.** This came from Arcanite. Each card has eight readings: how things are, a snag, a help and something to try, for each way up.
- **Yes or no.** Three cards, so there is always an answer. The right way up is yes. It is three coin tosses, and the README says so.
- **A simpler shuffle.** Six cards are drawn from 22, and a card that is already there is drawn again. It passed the same test for fairness.
- **64K.** The readings took it past 32K.

**The end of a reading.** Michael wants a QR code there, as NUMERON and ASTRON have, to a site at arcanon-2600, with the 2600 in its name. That is next.

**The web page, 2026-12-25.** Michael asked for a landing page that can be played in the browser, with "a little history and background to tarot cards", and the major and minor arcana explained. He also asked whether the cartridge should have both, "perhaps as an option". The plan is yes: the 22, or all 78.

- The first paintings were of a card table by candlelight, and they looked like poker. The Fool on the cliff, the first card of the pack, was the better cover. It took 22 paintings, because the dog kept multiplying.
- Every card is on the page, and turns upside down when it is pressed.

**The QR code, 2026-12-25.** Michael said "lets do the QR code", and asked for the emulator's author, Christian Speckner, to be credited on ASTRON's page as well as this one.

- The routine is ASTRON's. The message is new: 16 digits, for the spread and up to five cards, with room for all 78.
- The first codes were wrong. ARCANON's address is a letter longer than ASTRON's, and the routine had been told that ten bytes of the message change when it is nine.
- A reading of one card used to go straight back to the table. It ends on the whole reading now, like the others, so that it can be sent too.
- The report page asks "What did you ask?", because the console never knows. The question stays in the browser.
- It also takes cards laid out from a real pack.
- The first few yes or no games in a browser nearly all said no. The fairness test started the dice from anywhere, and a console always starts them from the same place, so the first half hour and more after switching on was tested too: 10,000 hands, as even as they should be. It had been luck.

**Things to print, 2026-12-25.** Michael asked for a box, a label, a poster of all the cards "(Atari version)", and "a deck that we could print on card, cut out", and whether the cards should be A6 or A7.

- A7, less a few millimetres. Eight cards of 70 by 100 mm go on an A4 sheet and leave the edge that home printers need. Real A7 would leave none.
- The backs look the same upside down, and are the same whichever way the sheet is turned over. If they were not, the back would give away an upside-down card.
- Three sheets hold 24 cards, so there were two to spare. One says how to play. The other has a QR code to the page that takes cards from a real pack.
- The first box cut off the Fool's bundle and feet. The row of cards moved to the side to make room.

**A song, 2026-12-25.** *Leap, but Look First*, hot-club gypsy swing, is on the page, with a **Listen to the song** button near the top. Generative AI models wrote the words from the cartridge's own readings and made the music and singing, and Michael picked it by ear from three takes. It was going to be called *Take the Dog*, from the Fool's card, but Michael found that confusing. It belongs to [Third Voice](https://third-voice.retroverse.studio/). It is not on the cartridge.

**A trailer, 2026-12-25.** Michael asked for one the day the page went up, watched it, and asked for it on the page. Three painted cards tell its story: the Fool, the Tower, and Death with a rose. The shuffle in it is the cartridge's own. A program shuffled until it had tables worth filming, and the poor deals were cut out.

**A title screen, and all 78 cards, 2026-12-25.** Michael asked for a title screen, and then for a choice of "22 or all 78".

- The title is the Fool, looking over a fan of cards, with the dog beside them. They were on the box already. The eyes and the tail move by copying a few rows of the picture over again.
- The 56 minor cards could have been a count of cups or swords, as in the old packs. Each shows a scene instead. That meant the readings could talk about what is in the picture: the fish in the cup, the boat with six swords in it, the cat on the Queen of Wands.
- The readings were written first, 448 of them, and the pictures drawn to match. Two lines out of the 448 were too long for the screen.
- In the first drawings the couple on the Four of Wands were one red block, eight flying sticks were a zigzag, and six swords in a boat looked like candles. They were drawn again.
- Up and down on the table choose the pack. The second line of words takes turns to say so, because nobody would guess.
- The cartridge went from 64K to 128K.
- The shuffle of all 78 was not quite fair. The old test passed, but one figure was higher than it should be, so the shuffle was copied in C and run 30 million times. Some cards came up beside each other about five percent too often, because one roll of the dice had a little to do with the next, and the old test did not roll them as fast as the cartridge does. Three rolls for each card, using only the last, cured it. The 22-card shuffle was close to fair all along.
- 78 cards and the two spare ones come to 80, which is exactly ten sheets of eight.

**A painted deck, 2026-12-25.** Michael asked whether an image model could make a second deck, for the cartridge or for the bigger web version. It is in the brief for the web version. A painting has too much in it for 48 dots by 62 rows.

**The manual, 2026-12-25.** Michael said yes to one. It has the controls, the spreads, what each card means, how the shuffle works, and a longer history than the web page.

- The cards' words in it were copied from the cartridge's own list by a script, so they match.
- The history was checked against its sources first. A date for Etteilla's book was wrong in the notes, and a well-known line about what Pamela Colman Smith was paid was left out, because neither page about her had it.
- Susan Blackmore tested tarot readings in 1983. Her paper is a scan with no text that a program could search, so its pages were read as pictures. Her first group did better than chance and the second did not, and the manual says both.

**A reader, 2026-12-25.** Michael asked which spreads there were, said yes to past, present and future, and wanted it "to feel like they have been to a reader". The Celtic Cross, with its ten cards, is saved for the web version.

- **The past** needed 156 new lines, because "it is turning" is no use about last year. **The future** gives something to try, so that the cartridge still predicts nothing.
- **The reader** was the model's answer to the second wish. A person who reads cards does not only say what each one means. They look at the table, notice that most of it is cups, or that everybody is upside down, and say so. The cartridge does that now, a piece at a time.
- The last thing it says is the card they all add up to, a trick that readers use. It is NUMERON's kind of sum.
- The rules are written three times, in Python, in the cartridge and on the web page, and the tests compare them.
- In the first version, pressing fire very quickly made the reader talk before it had looked at the cards, and it talked nonsense. A test found that.
- The shared part of the cartridge had 4 bytes free. The new room needed 6, so the list of spreads was packed tighter to find them. Now there are none.

**Three readers, 2026-12-25.** Asked whether the reader sounded right, or should be warmer or more mysterious, Michael asked whether that could be a setting, or would take more text.

- It takes more text, and there was room: 4K for each new reader. Giving every card's own reading three voices as well would have doubled the cartridge, so that is left for the web version.
- The rules did not change. A cheeky, a warm and a mysterious reader see the same things in the cards, and there are four ways to say each, as before. The hard part of the mysterious one was to be strange without telling the future.
- The model had said the choice would sit "next to 22 or 78 cards" on the title screen. That choice is at the table. The reader is chosen on the title, with left and right.
- Left and right also work when a reader has finished: another one takes the same cards. That was not asked for. It cost a few bytes and makes the three easy to compare.
- The QR code had no digits to spare. A card's number stops at 155 and has three digits, so the first card has 200 more for the warm reader and 400 for the mysterious one. Links made before still work.

**On to the big one (2026-12-26).** Michael wanted people to be able to stay with the Atari reading or take the same one to the full version. The reading page has a button for it now, See the full reading, and nothing has to be typed twice. The bigger ARCANON lays out the same cards, from its painted pack.

**Privacy first (2026-12-27).** Michael asked for this to be said clearly: private, and share it if you want to. The reading page, the front page and the manual now say that no server gets the reading, and why. The reading page has a button to copy the link.

**2026-12-27: the lettering.** The pages fetched their lettering from Google, which could see that somebody was visiting, though not the reading. It is kept on this site now.

**How it works, 2026-12-28.** Michael asked for a short page on how it works in every Fortune Machine, all alike, with a colour for each part. ESPERON had it first. Down on the title opens it: what you do in yellow, what it does in blue, what it is for in green.

- The cartridge only ever said which button to press. It never said what the machine was doing, or what to do with the answer.
- The part of the cartridge that is always in reach was full to the last byte, and a new page needs seven more there. The kit's table of rooms moved out to the new page's own slice, which left 42 bytes free. Fetching from there takes a few cycles more, and that made the blank picture before the QR code start one line late, for as long as the console was working the code out. A test with buttons pressed at random found it. A jump that did nothing useful is gone, and the picture starts on time again.
- **The manual, on your phone.** Michael asked if the page could have a code for the manual, for somebody at an emulator with a phone beside them. Down again draws it. The address never changes, so the finished squares are in the cartridge and the console works nothing out.

**White tells, yellow does, 2026-12-28.** Michael asked if the two lines of words could follow a standard: white for information, yellow for the stick and fire. There was none. So all five Fortune Machines have one rule now, in `tools/ink.py`, and one test for it.

- This one was nearly right already, with white over gold, and the others follow it. Its choices were white and are yellow now. The card that everything adds up to was the same yellow as the buttons under it, so it is green.

**2026-12-30, for fun.** Michael wanted to be sure that people know these are for fun. The manual and the web pages said so, and the cartridge did not. He asked for it to be done the same way in all seven. Under WHAT IT IS FOR, the page behind DOWN said "READ A CARD BY ITS PLACE. WHAT COMES TO MIND?" It starts with FUN. IT IS NOT SCIENCE. now. The web page has a part called "What this is", in the same words as the others, where it had one line at the foot.

**A link to the book, 2026-12-31.** Michael asked whether the books for beginners were with the cartridges, the bigger web versions, or both. This one was only with the bigger ARCANON, so the cartridge's page links to it now.

**The same Fool, 2027-01-02.** The box had one painting and the web page another. Michael liked the one on the page better, and asked if they could match. The left half of it is nearly the shape of the box, with the Fool, the dog and the sun all in it, so it is on the box and the labels now.
