; The program's variables, from the kit's ROOMZP. Eight more sit in the kit's
; multiply pointers, which nothing uses in a cartridge with KIT_NO_MULTIPLY.
sptr    = pSL                   ; two bytes: what the fixed slice's copies read
dslice  = pSH                   ; and the slice they read it from
rows    = pSH+1                 ; how many rows a column copy has, less 1
bi      = pDL                   ; scratch
bj      = pDL+1
bk      = pDH
low     = pDH+1                 ; the kernel's index of a column copy's bottom row

; What the rooms keep.
rnd     ds 4                    ; the dice: 32 bits, never 0
deck    ds 6                    ; the cards on the table, in order: the card times 2, and 1 if it is upside down
pick    ds 1                    ; the one that was picked
spread  ds 1                    ; which spread: 0 to 4
voice   ds 1                    ; which reader: 0 cheeky, 1 warm, 2 mysterious
pack    ds 1                    ; 0: the 22 cards. 1: all 78
place   ds 1                    ; how many of its places have a card
gone    ds 1                    ; a bit for each card taken from the table
took    ds 5                    ; the card in each place
at      ds 1                    ; the place being looked at
review  ds 1                    ; 1: a card looked at again, from the whole reading
; Two sounds at once: a step in SfxTab each, and frames left of it.
sfx     ds 2
sfxt    ds 2

; Room 0's own: the table.
ROOM0
zc      ds 23                   ; the colour of every row, by zone: the name 6, the cards 15, the words 2
Z_CARDS = 6
Z_SAY   = 21
state   ds 1                    ; 0 waiting, 1 shuffling, 2 the last shuffle, 3 choosing, 4 going
tcols   ds 1                    ; columns of the picture still to draw
say     ds 2                    ; the two lines of words
thalf   ds 1                    ; halves of them to draw
up      ds 1                    ; a bit for each card that is raised
want    ds 1                    ; and for each that should be
half    ds 1                    ; the card being moved is half done
sel     ds 1                    ; the card chosen
held    ds 1                    ; frames, up to 255
deal    ds 1                    ; the last shuffle's step. While waiting, how often the second line has changed
glow    ds 1                    ; the cards' colours move with it
ROOM0_END

; Room 1's, a card, over them.
        org ROOM0
crow    ds 1                    ; the card's row to copy next. $FF: done
cstep   ds 1                    ; 0 the back in the dark, 1 the back, 2 turning, 3 the words, 4 waiting
cwait   ds 1                    ; frames
cflip   ds 1                    ; 8: upside down. The players' reflect bit
cdark   ds 1                    ; 2 while there is nothing to see: goes to VBLANK
csrc    ds 1                    ; the picture's page in its slice
chalf   ds 1                    ; halves of the words to draw
cpage   ds 1                    ; 0 the place and the name, 1 the reading
krow    ds 1                    ; the kernel's row
kt      ds 1                    ; and its sixth column
cb      ds 8                    ; a row on its way: six columns, the ink and the paper
ROOM1_END

; Room 2's, the whole reading. The colours first, where the kernel looks for them.
        org ROOM0+23
lsel    ds 1                    ; the line chosen: a place, or, after the last, the phone and SHUFFLE AGAIN
ldraw   ds 1                    ; halves of lines drawn
lyes    ds 1                    ; how many cards are the right way up
ROOM2_END

; Room 3's, the QR code.
        org ROOM0
qec     ds 26                   ; the correction bytes; before that, the reading's digits
qstep   ds 1                    ; what to do next
qi      ds 1                    ; how far it has got
qready  ds 1                    ; $80: there is a code to show
qk      ds 1                    ; the byte of the message
qb      ds 1                    ; and its bits, as they go
qv      ds 9                    ; the nine bytes that change
qmask   ds 1                    ; the dots of a byte to turn over
ROOM3_END

; Room 4's, the title. The colours first, as in room 2.
        org ROOM0+23
icols   ds 1                    ; columns of the picture still to draw
ihalf   ds 1                    ; halves of the words to draw
ibits   ds 1                    ; the eyes' two columns and the tail, to draw again
iris    ds 1                    ; how many zones are lit
imode   ds 1                    ; 0, or frames since fire
itick   ds 1                    ; frames
iwait   ds 1                    ; frames the words have been there
isay    ds 1                    ; which words
istep   ds 1                    ; which look
ilook   ds 1                    ; frames left of it
ieye    ds 1                    ; the eyes: ahead, left, right, shut
itail   ds 1
ROOM4_END

; Room 5's, the reader. The colours first, as in room 2.
        org ROOM0+23
rsuit   ds 5                    ; how many cards are big ones, wands, cups, swords, pentacles
rpart   ds 3                    ; and how many of the big ones are from each part of the pack
rdown   ds 1                    ; how many are upside down
rface   ds 1                    ; how many are people
rsum    ds 1                    ; the cards' numbers, added
rtwice  ds 1                    ; a number that came twice, from 0. $FF: none
rseen   ds 2                    ; a bit for each number that came
rall    ds 1                    ; took, added: which way to say it
rcard   ds 1                    ; cards looked at, and 1 more when the words are chosen
rsay    ds 1                    ; halves of lines drawn
rbeat   ds 1                    ; how far the reader has got
rwait   ds 1                    ; frames to the next beat
rline   ds 6                    ; a line in its slice: hello, the first remark, the second, the card, what it says, and the fixed ones
ROOM5_END
