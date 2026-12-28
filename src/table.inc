; table.inc: the table, the kit's room 0. Six cards face down. Left and right
; choose a spread, up and down the 22 cards or all 78, and fire held shuffles while the player thinks of a
; question. Then the player picks a card for each place in the spread. A card
; that has been taken leaves a gap.
;
; The dice turn on every frame of a shuffle. When fire is let go, six cards are
; drawn from the pack, one at a time and each either way up, so every card is as
; likely as any other and a short hold is as fair as a long one.

TCOL_TICKS = 42                 ; a column of 80 rows
THOP_TICKS = 28                 ; half a card, raised or put back
TDEAL_TICKS = 30                ; a card drawn: 27 at most
TSAY_FRAMES = 150               ; how long the second line stays while it takes turns
TIDLE = 48                      ; times it changes before the title comes back: two minutes
HOP_LOW = 20                    ; the kernel's index of a card's bottom row, and the 42 rows it moves in
HOP_ROWS = 41

        SUBROUTINE
TaInit  ldx #ROOM0_END-ROOM0-1
        lda #0
.z      sta ROOM0,x
        dex
        bpl .z
        sta sfx
        sta sfx+1
        sta sfxt
        sta sfxt+1
        ldx #12
        stx tcols
        ldx #4
        stx thalf
        lda rnd                 ; at power on: any start but 0, and the title first
        ora rnd+1
        ora rnd+2
        ora rnd+3
        bne .out
        lda #$C3
        sta rnd
        sta rnd+1
        sta rnd+2
        sta rnd+3
        lda #4
        sta nextroom
.out    lda place               ; back from a card, with more to pick?
        beq TaFresh
        lda #3
        sta state
        lda gone
        sta up
        ldx #$FF
        jmp TaNext

; TaFresh: nothing picked, and a spread to choose.
TaFresh ldx spread
        stx say                 ; the first four lines are the spreads
        lda #0
        sta held
        sta deal
        lda #SAY_HOLD
        bne TaSays

; TaPick: ask for the next place's card.
TaPick  lda place
        jsr PlaceId
        clc
        adc #SAY_PICK
        sta say
        lda #SAY_TURN
TaSays  sta say+1
        lda #4
        sta thalf
        rts

; TaNext: the next card right of X that is still there, and ask for it.
TaNext  jsr TaRight
        jmp TaPick

        SUBROUTINE
TaWork  cmp #0
        bne .draw
        jsr Sound
        jsr Rand
        jsr TaInput
        jsr TaCols
.draw   lda tcols
        beq .hop
        TIME_LEFT TCOL_TICKS
        bcc .out
        jsr TaCol
        jmp .draw
.hop    lda state
        cmp #2
        bne .h
        TIME_LEFT TDEAL_TICKS
        bcc .out
        jmp TaDeal
.h      lda up
        cmp want
        beq .say
        TIME_LEFT THOP_TICKS
        bcc .out
        jsr TaHop
        jmp .h
.say    lda thalf
        beq .out
        TIME_LEFT TEXT_TICKS+4
        bcc .out
        jsr TaSay
        jmp .say
.out    rts

; ---------------------------------------------------------------- the controls
        SUBROUTINE
TaInput lda btnNew
        lsr
        bcc .on
        lda #0                  ; RESET: start again
        sta place
        sta gone
        sta nextroom
        rts
.on     lda tcols
        bne .out
        ldx state
        beq .wait
        dex
        beq .shuf
        dex
        beq .out
        dex
        beq .choose
        inc held                ; 4: the card is on its way
        lda held
        cmp #20
        bcc .out
        lda #1
        sta nextroom
.out    rts
.wait   lda btnNew
        bmi .start
        and #2                  ; SELECT, as right: the next spread
        bne .more
        lda joyNew
        bmi .more
        asl
        bmi .left
        jmp TaPack
.left   ldx spread
        lda SpPrev,x
        jmp .sp
.more   ldx spread
        lda SpNext,x
.sp     sta spread
        lda #SFX_MOVE
        jsr Play0
        jmp TaFresh
.start  lda #SAY_THINK
        ldx spread
        cpx #3
        bne .q
        lda #SAY_ASK            ; yes or no: it has to be that kind of question
.q      sta say
        lda #0
        sta held
        inc state
        lda #SAY_LET
        jmp TaSays
.shuf   inc glow
        lda btn
        bpl .stop
        lda frame               ; a card hops every fourth frame
        and #3
        bne .out
        lda rnd
        and #7
        cmp #6
        bcs .out
        tax
        lda Bit6,x
        eor want
        sta want
        lda #SFX_RIFF
        jmp Play0
.stop   lda #0
        sta want
        sta deal
        inc state
        rts
.choose lda btnNew
        bmi .fire
        lda joyNew
        bmi .right
        asl
        bpl .out
        ldx sel                 ; left, over the gaps
.l      dex
        bpl .l1
        ldx #5
.l1     lda Bit6,x
        and gone
        bne .l
        jsr TaSel
        jmp .moved
.right  ldx sel
        jsr TaRight
.moved  lda #SFX_MOVE
        jmp Play0
.fire   ldx sel
        lda gone
        ora Bit6,x
        sta gone
        lda deck,x
        sta pick
        ldx place
        stx at
        sta took,x
        lda #0
        sta review
        sta held
        inc state
        lda #SFX_PICK
        jmp Play0

; TaPack: up and down, while waiting: the 22 cards, or all 78. A = the stick, turned left once.
        SUBROUTINE
TaPack  asl                     ; down: the 22. Up: all 78
        bmi .less
        asl
        bmi .all
        inc held                ; the second line takes turns
        lda held
        cmp #TSAY_FRAMES
        bcc .rts
        inc deal
        lda deal
        cmp #TIDLE
        bcs .title
        lsr
        lda #SAY_HOLD
        bcc .two
        bcs .pack
.less   lda #0
        beq .p
.all    lda #1
.p      sta pack
        lda #SFX_MOVE
        jsr Play0
        lda #1                  ; so that HOLD FIRE is next
        sta deal
.pack   lda pack
        clc
        adc #SAY_PACK
.two    sta say+1
        lda #0
        sta held
        lda #2                  ; only the second line
        sta thalf
.rts    rts
.title  lda #4
        sta nextroom
        rts

; TaRight: choose the next card right of X. There is always one: six cards, five places at most.
TaRight inx
        cpx #6
        bcc .r
        ldx #0
.r      lda Bit6,x
        and gone
        bne TaRight
TaSel   stx sel
        lda Bit6,x
        ora gone                ; the gaps are cards raised out of sight
        sta want
        rts

Bit6    .byte 1, 2, 4, 8, 16, 32
        include "order.inc"

; TaDeal: draw the next of the six. A roll is a card and which way up it is: its
; low six bits for the 22, all eight for the 78. 44 and over, or 156, is no card, and a card that is there already
; will not do: both are rolled again, so nothing is favoured.
        SUBROUTINE
TaDeal  ldx #3                  ; three rolls, and only the last is used: one
.roll   jsr Rand                ; roll has a little to do with the next, and
        dex                     ; some of the 78 came up together too often
        bne .roll
        ldx pack
        and .mask,x
        cmp .many,x
        bcs .out
        sta bi
        ldx deal
.c      dex
        bmi .new
        lda deck,x
        eor bi
        cmp #2                  ; the same but for the way up
        bcs .c
        rts
.new    ldx deal
        lda bi
        sta deck,x
        inx
        stx deal
        cpx #6
        bne .out
        inc state
        ldx #$FF
        jmp TaNext
.out    rts
.mask   .byte $3F, $FF
.many   .byte 44, 156

; ---------------------------------------------------------------- drawing
        SUBROUTINE
TaCol   dec tcols
        ldx tcols
        lda ColLo,x
        sta sptr
        lda ColHi,x
        sta sptr+1
        lda #SL_TABLE
        sta dslice
        lda #79
        sta rows
        ldy #0
        sty low
        txa
        lsr
        tay
        lda Bit6,y
        and gone
        beq .go
        lda #17                 ; its card was taken: only the name above it
        sta rows
        lda #62
        sta low
        clc
        adc sptr
        sta sptr
        bcc .go
        inc sptr+1
.go     jmp AsCol
ColLo
.k      SET 0
        REPEAT 12
        .byte <(TabPic+.k*80)
.k      SET .k+1
        REPEND
ColHi
.k      SET 0
        REPEAT 12
        .byte >(TabPic+.k*80)
.k      SET .k+1
        REPEND

; TaHop: the left or right half of the first card that is not where it should be.
        SUBROUTINE
TaHop   lda up
        eor want
        ldx #$FF
.f      inx
        lsr
        bcc .f
        stx bi
        lda #SL_TABLE
        sta dslice
        lda #HOP_ROWS
        sta rows
        lda #HOP_LOW
        sta low
        ldy half
        lda BackLo,y
        sta sptr
        lda BackHi,y
        sta sptr+1
        lda want                ; down: the six blank rows under it are left out
        and Bit6,x
        bne .up
        lda sptr
        clc
        adc #6
        sta sptr
        bcc .up
        inc sptr+1
.up     txa
        asl
        adc half
        tax
        lda half
        eor #1
        sta half
        bne .go
        ldy bi                  ; both halves: it is there
        lda up
        eor Bit6,y
        sta up
.go     jmp AsCol
BackLo  .byte <BackL, <BackR
BackHi  .byte >BackL, >BackR

; TaSay: a half of a line of words. thalf 4, 3: the first line; 2, 1: the second.
        SUBROUTINE
TaSay   dec thalf
        ldx thalf
        ldy say
        cpx #2
        bcs .one
        ldy say+1
.one    lda SayLo,y
        sta tptr
        lda SayHi,y
        sta tptr+1
        lda SayRow,x
        sta trow
        lda #SL_MENU
        sta dslice
        lda SayCol,x
        jmp FarStr
SayRow  .byte 73, 73, 65, 65
SayCol  .byte 12, 0, 12, 0
SayLo
.k      SET 0
        REPEAT SAYS
        .byte <(TabSay+.k*24)
.k      SET .k+1
        REPEND
SayHi
.k      SET 0
        REPEAT SAYS
        .byte >(TabSay+.k*24)
.k      SET .k+1
        REPEND

; TaCols: the colour of every zone. While the cards are shuffled a rainbow
; runs through them.
        SUBROUTINE
TaCols  lda tcols
        beq .on
        rts
.on     ldx #5
.a      lda NameHue,x
        sta zc,x
        dex
        bpl .a
        ldx say                 ; white, or yellow for what the stick and fire do
        lda TabInk,x
        sta zc+Z_SAY
        ldx say+1
        lda TabInk,x
        sta zc+Z_SAY+1
        lda state
        cmp #1
        beq .rain
        ldx #14
.b      lda CardHue,x
        sta zc+Z_CARDS,x
        dex
        bpl .b
        rts
.rain   ldx #14
        lda glow
        lsr
        sta bi
.c      txa
        clc
        adc bi
        asl
        asl
        asl
        asl
        ora #$0A
        sta zc+Z_CARDS,x
        dex
        bpl .c
        rts
NameHue .byte $1E, $1E, $1E, $1C, $2A, $2A
CardHue .byte $5A, $5A, $5A, $5C, $6A, $6A, $6C, $6C, $7A, $7A, $7C, $7C, $8A, $8A, $8C
        include "table_words.inc"
