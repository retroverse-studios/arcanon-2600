; table.inc: the table, the kit's room 0. Six cards face down. Hold fire to
; shuffle, let go to stop, choose one with the stick, and fire turns it over.
;
; Three cards are drawn so far, and each lies there twice, once either way up.
; Every frame of a shuffle turns the dice. When fire is let go, five swaps
; put the six in an order where every one is as likely as any other
; (Fisher and Yates's shuffle), so a short hold is as fair as a long one.

TCOL_TICKS = 42                 ; a column of 80 rows
THOP_TICKS = 28                 ; half a card, raised or put back
TDEAL_TICKS = 27                ; a swap: 24 at most
SAY_HOLD = 0
SAY_SHUF = 1
SAY_PICK = 2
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
        lda rnd                 ; at power on: any start but 0
        ora rnd+1
        ora rnd+2
        ora rnd+3
        bne .out
        lda #$C3
        sta rnd
        sta rnd+1
        sta rnd+2
        sta rnd+3
        ldx #5                  ; and the cards in order
.d      txa
        sta deck,x
        dex
        bpl .d
.out    rts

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
        TIME_LEFT TEXT_TICKS+3
        bcc .out
        jsr TaSay
        jmp .say
.out    rts

; ---------------------------------------------------------------- the controls
        SUBROUTINE
TaInput lda tcols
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
        bpl .out
        lda #SAY_SHUF
        sta say
        lda #4
        sta thalf
        lda #0
        sta held
        inc state
        rts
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
        lda #5
        sta deal
        inc state
        rts
.choose lda btnNew
        bmi .fire
        lda joyNew
        bmi .right
        asl
        bpl .out
        dec sel                 ; left
        bpl .moved
        lda #5
        sta sel
        bne .moved
.right  ldx sel
        inx
        cpx #6
        bcc .r
        ldx #0
.r      stx sel
.moved  ldx sel
        lda Bit6,x
        sta want
        lda #SFX_MOVE
        jmp Play0
.fire   ldx sel
        lda deck,x
        sta pick
        lda #0
        sta held
        inc state
        lda #SFX_PICK
        jmp Play0

Bit6    .byte 1, 2, 4, 8, 16, 32

; TaDeal: swap card `deal` with one of those from 0 to itself, each as likely.
; A roll too high to share out evenly is thrown again next frame.
        SUBROUTINE
TaDeal  jsr Rand
        ldx deal
        ldy RollMax,x
        beq .ok                 ; 0: all 256 will do
        cmp RollMax,x
        bcs .out
.ok     ldy deal
        iny
        sty bi
.m      cmp bi                  ; the remainder: twice as fast for small shares, by taking eights first
        bcc .got
        sbc bi
        jmp .m
.got    tay
        lda deck,y
        sta bj
        lda deck,x
        sta deck,y
        lda bj
        sta deck,x
        dec deal
        bne .out
        inc state
        lda #0
        sta sel
        lda #1
        sta want
        lda #SAY_PICK
        sta say
        lda #4
        sta thalf
.out    rts
RollMax .byte 0, 0, 255, 0, 255, 252    ; the most of 256 that 1 to 6 divide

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
        lda #0
        sta low
        jmp AsCol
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
        lda say
        asl
        ldx thalf
        cpx #2
        bcs .one
        ora #1
.one    tay                     ; the line
        lda SayLo,y
        sta tptr
        lda SayHi,y
        sta tptr+1
        lda SayRow,x
        sta trow
        lda SayCol,x
        sta tcol
        clc
        adc tptr
        sta tptr
        bcc .n
        inc tptr+1
.n      lda #12
        sta tlen
        jmp DrawStr
SayRow  .byte 73, 73, 65, 65
SayCol  .byte 12, 0, 12, 0
SayLo
.k      SET 0
        REPEAT 6
        .byte <(TabSay+.k*24)
.k      SET .k+1
        REPEND
SayHi
.k      SET 0
        REPEAT 6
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
        lda #$0E
        sta zc+Z_SAY
        lda #$2C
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
