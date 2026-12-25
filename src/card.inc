; card.inc: one card, large. The kit's room 1. CdKernel, in the fixed slice,
; draws it from the cartridge's RAM.
;
; The back goes into the RAM first, with the screen dark. Then the face is
; copied over it from the top, two rows a frame, so the card turns over
; before the player's eyes. Then its place in the spread and its name. Fire
; turns to what it says there, and fire again goes back to the table, or to
; the whole reading when every place has a card.

CROW_TICKS = 9                  ; a row of a card
BACK_PAGE = $F4                 ; the back comes after the 78: the third card of its slice
BACK_SLICE = SL_DECK+19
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
        lda #BACK_SLICE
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
        TIME_LEFT TEXT_TICKS+6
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
CdInput lda btnNew
        lsr
        bcs .fresh              ; RESET: start again
        lda cstep
        cmp #1
        beq .back
        cmp #4
        bne .out
        lda btnNew
        beq .out
        lda cpage
        bne .done
        inc cpage               ; what it says
        dec cstep
        lda #4
        sta chalf
        lda #SFX_MOVE
        jmp Play0
.done   lda review
        bne .list
        inc place
        ldx spread
        lda place
        cmp SpreadN,x
        bcc .table              ; every place has a card:
        lda .last,x             ; the reader, or the list
        bne .to
.list   lda #2
.to     sta nextroom
.out    rts
.fresh  lda #0
        sta place
        sta gone
.table  lda #0
        sta nextroom
        rts
.last   .byte 2, 5, 5, 2, 5
.back   inc cwait
        lda cwait
        cmp #C_SHOW
        bcc .out
        inc cstep               ; turn it over
        lda #CROWS-1
        sta crow
        lda pick                ; four cards to a slice, two pages a card
        and #6
        ora #$F0
        sta csrc
        lda pick
        lsr
        lsr
        lsr
        clc
        adc #SL_DECK
        sta dslice
        lda #SFX_TURN
        jmp Play0

; CdSay: a half of a line of words, as the table's TaSay.
        SUBROUTINE
CdSay   dec chalf
        bne .on
        inc cstep
.on     lda #SL_NAMES
        sta dslice
        lda at
        jsr PlaceId             ; X: the place
        lda pick
        lsr
        tay                     ; Y: the card. Carry: upside down
        txa
        rol
        tax                     ; X: the place, and which way up
        lda cpage
        bne .read
        lda chalf
        cmp #2
        bcs .place
        lda CNameLo,y
        sta tptr
        lda CNameHi,y
        jmp .go
.place  lda #SL_LIST            ; the places' names are there
        sta dslice
        lda CPlaceLo,x
        sta tptr
        lda CPlaceHi,x
        jmp .go
.read   lda KindOf,x            ; which of its readings: four slices to a kind
        clc
        adc #SL_READ
        tay
        lda pick
.s      cmp #39                 ; 39 to a slice
        bcc .got
        sbc #39
        iny
        bne .s
.got    sty dslice
        tay
        lda CReadLo,y
        sta tptr
        lda CReadHi,y
        sta tptr+1
        lda chalf
        cmp #2
        bcs .rts
        lda tptr                ; the second line
        adc #24
        sta tptr
        lda tptr+1
        adc #0
.go     sta tptr+1
.rts    ldx chalf
        lda CSayRow,x
        sta trow
        lda CSayCol,x
        jmp FarStr
CSayRow .byte 74, 74, 67, 67
CSayCol .byte 12, 0, 12, 0

        MAC LINES               ; {1} addresses, from {2}, {3} apart: the low bytes, or the high
.k      SET 0
        REPEAT {1}
        .byte {4}({2}+.k*{3})
.k      SET .k+1
        REPEND
        ENDM
CNameLo LINES 78, Names, 24, <
CNameHi LINES 78, Names, 24, >
CPlaceLo LINES 26, PlaceNames, 24, <
CPlaceHi LINES 26, PlaceNames, 24, >
CReadLo LINES 39, $F000, 48, <
CReadHi LINES 39, $F000, 48, >
        include "kinds.inc"
