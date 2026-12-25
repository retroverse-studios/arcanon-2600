; card.inc: one card, large. The kit's room 1. CdKernel, in the fixed slice,
; draws it from the cartridge's RAM.
;
; The back goes into the RAM first, with the screen dark. Then the face is
; copied over it from the top, two rows a frame, so the card turns over
; before the player's eyes. Then its name and its line. Fire goes back to
; the table.

CROW_TICKS = 9                  ; a row of a card
BACK_PAGE = $F6                 ; the back is the fourth card of the slice
C_SHOW  = 30                    ; frames the back is seen

        SUBROUTINE
CdInit  ldx #ROOM1_END-ROOM0-1
        lda #0
.z      sta ROOM0,x
        dex
        bpl .z
        lda pick
        lsr
        bcc .up
        lda #8
        sta cflip
.up     lda #2
        sta cdark
        lda #CROWS-1
        sta crow
        lda #BACK_PAGE
        sta csrc
        lda #SL_DECK
        sta dslice
        rts

        SUBROUTINE
CdWork  cmp #0
        bne .draw
        jsr Sound
        jsr Rand
        jsr CdInput
        lda cstep
        cmp #2
        bne .draw
        TIME_LEFT CROW_TICKS    ; turning: two rows before the picture, none after
        bcc .out
        jsr CdNext
        TIME_LEFT CROW_TICKS
        bcc .out
        jmp CdNext
.draw   lda cstep
        bne .words
        TIME_LEFT CROW_TICKS    ; the back: as fast as it will go
        bcc .out
        jsr CdNext
        jmp .draw
.words  cmp #3
        bne .out
        TIME_LEFT TEXT_TICKS+3
        bcc .out
        jmp CdSay
.out    rts

; CdNext: the next row down. After the last, the next step.
CdNext  ldx crow
        bmi .out
        jsr CdRow
        dec crow
        bpl .out
        inc cstep
        lda cstep
        cmp #1
        bne .face
        lda #0                  ; the back is there: lights on
        sta cdark
        rts
.face   lda #4
        sta chalf
        rts

; ---------------------------------------------------------------- the controls
        SUBROUTINE
CdInput lda cstep
        cmp #1
        beq .back
        cmp #4
        bne .out
        lda btnNew
        beq .out
        lda #0
        sta nextroom
.out    rts
.back   inc cwait
        lda cwait
        cmp #C_SHOW
        bcc .out
        inc cstep               ; turn it over
        lda #CROWS-1
        sta crow
        lda pick
        and #$FE                ; two pages a card
        ora #$F0
        sta csrc
        lda #SFX_TURN
        jmp Play0

; CdSay: a half of a line of words, as the table's TaSay.
        SUBROUTINE
CdSay   dec chalf
        bne .on
        inc cstep
.on     lda pick
        asl
        ldx chalf
        cpx #2
        bcs .one
        ora #1
.one    tay
        lda CSayLo,y
        sta tptr
        lda CSayHi,y
        sta tptr+1
        lda CSayRow,x
        sta trow
        lda CSayCol,x
        sta tcol
        clc
        adc tptr
        sta tptr
        bcc .n
        inc tptr+1
.n      lda #12
        sta tlen
        jmp DrawStr
CSayRow .byte 74, 74, 67, 67
CSayCol .byte 12, 0, 12, 0
CSayLo
.k      SET 0
        REPEAT 12
        .byte <(CardSay+.k*24)
.k      SET .k+1
        REPEND
CSayHi
.k      SET 0
        REPEAT 12
        .byte >(CardSay+.k*24)
.k      SET .k+1
        REPEND
        include "card_words.inc"
