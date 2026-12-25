; This cartridge's own routines in the fixed slice: what must run while the
; cartridge's RAM, or a slice of data, is in the window instead of the program.
; AsKernel, AsCol and the sounds are ASTRON's and NUMERON's.
;
;   AsKernel  the table: the kit's picture, with a colour for every row
;   CdKernel  a card: 48 dots by 62 rows, with an ink and a paper for every row
;   AsCol     a column of a picture, from a data slice to the RAM
;   CdRow     a row of a card, from its slice to the RAM, either way up
;   Rand      a byte from the dice
;   FarStr    half a line of words from another slice
;   QrPut, QrTurn, QrShow, Peek   the QR code's
;   PlaceId   which place of the spread this is
;   Sound, Play0   the sounds

; The zone of each row, by the kernel's index: 79 - row.
; Rows 0-17 the name, 18-62 the cards, 63-70 and 71-79 the words.
        IF >* != >(* + 79)
            ALIGN 256
        ENDIF
ZoneOf  ds 9, Z_SAY+1
        ds 8, Z_SAY
.z      SET Z_SAY-1
        REPEAT 21
        .byte .z, .z, .z
.z      SET .z - 1
        REPEND
        IF * - ZoneOf != 80
            ECHO "ZoneOf is not 80 rows"
            ERR
        ENDIF
        IF >ZoneOf != >(ZoneOf + 79)
            ECHO "ZoneOf crosses a page: the kernel's ldx would take a cycle more"
            ERR
        ENDIF

; These are here, and not further on, to fill the gap before the kernel's page.
; ---------------------------------------------------------------- copies
; AsCol: rows+1 bytes from sptr, in slice dslice, to column X (0-11) of the
; picture, bottom row first, from the kernel's index `low` up.
        SUBROUTINE
AsCol   lda ColWLo,x
        clc
        adc low
        sta wp
        lda ColWHi,x
        sta wp+1
        ldy rows
.c      ldx dslice
        stx $3F
        lda (sptr),y
        ldx #RAM_PIC
        stx $3E
        sta (wp),y
        dey
        bpl .c
AsBack  lda curslice
        sta $3F
        rts

; ---------------------------------------------------------------- the dice
; Rand: A = a byte. Eight turns of a 32-bit shift register that goes through
; every number but 0. Sixteen bits were not enough: one order of six cards came
; up more often than another. The table turns it every frame, so what it says
; when fire is let go is up to the player's thumb.
        SUBROUTINE
Rand    ldy #8
.t      lsr rnd+3
        ror rnd+2
        ror rnd+1
        ror rnd
        bcc .n
        lda rnd+3
        eor #$80
        sta rnd+3
        lda rnd+2
        eor #$20
        sta rnd+2
        lda rnd
        eor #$03
        sta rnd
.n      dey
        bne .t
        lda rnd
        rts

; ---------------------------------------------------------------- the kernel
; The kit's scanline picture (kit/KIT.md, "Scanlines, not flicker") with a
; colour for each row, set while the beam is still left of the picture. The
; top line of a row shows the even strips and the bottom line the odd ones,
; so nothing flickers. An HMOVE at the start of the bottom line moves the
; players 8 dots right, and one at its very end, cycle 73, moves them back.
        SUBROUTINE
AsKernel
        lda #RAM_PIC
        sta $3E
        ldy #79
        IF (<*) > $94           ; the loop must not cross a page
            jmp .go
            ALIGN 256
        ENDIF
.go     sta WSYNC
AsS     ldx ZoneOf,y            ; 4
        lda zc,x                ; 8
        sta COLUP0              ; 11
        sta.w COLUP1            ; 15
        lda COL0,y              ; 19
        sta GRP0                ; 22
        lda COL2,y              ; 26
        sta GRP1                ; 29
        ldx COL8,y              ; 33
        lda COL4,y              ; 37
        sta GRP0                ; 40
        lda COL6,y              ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        lda COL10,y             ; 54
        sta GRP1                ; 57
        lda #$80                ; 59
        sta HMP0                ; 62
        sta HMP1                ; 65
        sta WSYNC
        sta HMOVE               ; 3
        lda COL1,y              ; 7
        sta GRP0                ; 10
        lda COL3,y              ; 14
        sta GRP1                ; 17
        ldx COL9,y              ; 21
        jsr Return              ; 33: time to pass. The stack is empty here
        bit frame               ; 36
        lda COL5,y              ; 40
        sta GRP0                ; 43
        lda COL7,y              ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda COL11,y             ; 57
        sta GRP1                ; 60
        lda #0                  ; 62
        sta HMP0                ; 65
        sta HMP1                ; 68
        dey                     ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        bpl AsS                 ; 76, the next line's 0
        IF >AsS != >*
            ECHO "AsKernel's loop crosses a page: the branch back would take a cycle more"
            ERR
        ENDIF
        jmp HiOff

; ---------------------------------------------------------------- sound
; Two voices. A sound is a list of steps: tone, pitch, volume, frames. 0 frames ends it.
        SUBROUTINE
Play0   sta sfx
        lda #0
        sta sfxt
        rts

Sound   ldx #1
.v      lda sfxt,x
        beq .next
        dec sfxt,x
        jmp .n
.next   ldy sfx,x
        beq .n
        lda SfxTab+3,y
        beq .stop
        sta sfxt,x
        lda SfxTab,y
        sta AUDC0,x
        lda SfxTab+1,y
        sta AUDF0,x
        lda SfxTab+2,y
        sta AUDV0,x
        tya
        clc
        adc #4
        sta sfx,x
        bne .n
.stop   sta AUDV0,x
        sta sfx,x
.n      dex
        bpl .v
        rts

; ---------------------------------------------------------------- a card
; Four columns of 62 rows to a page, so no index crosses one. Index 0 is the
; bottom row. tools/data.py lays a card out in ROM in the same way.
CC0     = $F000
CC1     = $F000+62
CC2     = $F000+124
CC3     = $F000+186
CC4     = $F100
CC5     = $F100+62
CINK    = $F100+124
CPAPER  = $F100+186
CROWS   = 62

; Six sprites side by side, 48 dots, in the middle of the screen. The
; playfield is black and covers everything beside them, so the background's
; colour is the card's paper. A row is two lines of exactly 76 cycles, with no
; WSYNC: the ink and the paper change on the first, where there is time, and
; the row is counted on the second. The four writes ending at cycles 45, 48, 51
; and 54 each land while the sprite they change is not being drawn.
; 128 lines: 2 to set up, 124 of card, 2 to give the kit its sprites back.
        SUBROUTINE
CdKernel
        sta WSYNC
        lda #3                  ; 2: three copies, close together
        sta NUSIZ0              ; 5
        sta NUSIZ1              ; 8
        lda #1                  ; 10
        sta VDELP0              ; 13
        sta VDELP1              ; 16
        lda #$10                ; 18
        sta HMP0                ; 21
        asl                     ; 23
        sta HMP1                ; 26
        lda #0                  ; 28
        sta COLUPF              ; 31
        nop                     ; 33
        nop                     ; 35
        nop                     ; 37
        sta RESP0               ; 40: dot 56 after the HMOVE
        sta RESP1               ; 43: dot 64
        lda cflip
        sta REFP0
        sta REFP1
        lda #$11                ; the playfield's right half is its left's mirror
        sta CTRLPF
        sta WSYNC
        sta HMOVE               ; 3
        lda #$F0                ; 5
        sta PF0                 ; 8
        lda #$FF                ; 10
        sta PF1                 ; 13
        lda #$03                ; 15
        sta PF2                 ; 18
        lda #CROWS-1            ; 20
        sta krow                ; 23
        lda #RAM_CARD           ; 25
        sta $3E                 ; 28
        lda cdark               ; 31
        sta VBLANK              ; 34
        ldy #CROWS-1            ; 36
        jsr Return              ; 48
        jmp .go                 ; 51
        IF (<*) > $80           ; the loop must not cross a page
            ALIGN 256
        ENDIF
.go     jmp .in                 ; 54
.in     nop                     ; 56
        nop                     ; 58
        nop                     ; 60
CdLoop  lda CINK,y              ; 64
        sta COLUP0              ; 67
        sta COLUP1              ; 70
        lda CPAPER,y            ; 74
        sta COLUBK              ; 1
        lda CC0,y               ; 5
        sta GRP0                ; 8
        lda CC1,y               ; 12
        sta GRP1                ; 15
        lda CC2,y               ; 19
        sta GRP0                ; 22
        lda CC5,y               ; 26
        sta kt                  ; 29
        ldx CC4,y               ; 33
        lda CC3,y               ; 37
        ldy kt                  ; 40
        nop                     ; 42
        sta GRP1                ; 45
        stx GRP0                ; 48
        sty GRP1                ; 51
        sta GRP0                ; 54
        ldy krow                ; 57
        dec krow                ; 62
        lda CC0,y               ; 66
        sta GRP0                ; 69
        lda CC1,y               ; 73
        sta GRP1                ; 76
        lda CC2,y               ; 4
        sta GRP0                ; 7
        lda CC5,y               ; 11
        sta kt                  ; 14
        ldx CC4,y               ; 18
        lda CC3,y               ; 22
        ldy kt                  ; 25
        jsr Return              ; 37: the stack is empty here
        bit frame               ; 40
        nop                     ; 42
        sta GRP1                ; 45
        stx GRP0                ; 48
        sty GRP1                ; 51
        sta GRP0                ; 54
        ldy krow                ; 57
        bpl CdLoop              ; 60
        IF >CdLoop != >*
            ECHO "CdKernel's loop crosses a page: the branch back would take a cycle more"
            ERR
        ENDIF
        lda #0
        sta GRP0
        sta GRP1
        sta GRP0
        sta WSYNC
        sta COLUBK              ; 3
        sta PF0                 ; 6
        sta PF1                 ; 9
        sta PF2                 ; 12
        lda #6                  ; 14: the kit's sprites again
        sta NUSIZ0              ; 17
        sta NUSIZ1              ; 20
        lda PlaceP0             ; 24
        sta HMP0                ; 27
        bit frame               ; 30
        sta RESP0               ; 33
        nop                     ; 35
        sta RESP1               ; 38
        lda PlaceP1             ; 42
        sta HMP1                ; 45
        lda #0                  ; 47
        sta VDELP0              ; 50
        sta VDELP1              ; 53
        sta REFP0               ; 56
        sta REFP1               ; 59
        lda #$10                ; 61
        sta CTRLPF              ; 64
        sta WSYNC
        sta HMOVE               ; 3
        lda #CARD_SAY           ; 5: the words' colour
        sta COLUP0              ; 8
        sta COLUP1              ; 11
        jsr Return              ; 23
        nop                     ; 25
        sta HMCLR               ; 28
        jmp HiTail
CARD_SAY = $2C

; CdRow: row X of the card shown (0 the bottom) from the picture at page csrc
; of slice dslice. Upside down, the rows come from the other end and the
; columns from the other side, and the kernel's reflect bit turns each byte.
        SUBROUTINE
CdRow   stx bi
        txa
        ldy cflip
        beq .r
        eor #$FF
        sec
        adc #CROWS-1            ; 61 - row
.r      tay
        sty bj
        lda #0
        sta sptr
        lda csrc
        sta sptr+1
        lda dslice
        sta $3F
        ldx #0
.a      lda (sptr),y
        sta cb,x
        tya
        clc
        adc #CROWS
        tay
        inx
        cpx #4
        bne .a
        inc sptr+1
        ldy bj
.b      lda (sptr),y
        sta cb,x
        tya
        clc
        adc #CROWS
        tay
        inx
        cpx #8
        bne .b
        lda #RAM_CARD
        sta $3E
        lda cflip
        beq .put
        ldx #2                  ; upside down: the six columns change ends
        ldy #3
.s      lda cb,x
        pha
        lda cb,y
        sta cb,x
        pla
        sta cb,y
        iny
        dex
        bpl .s
.put    ldy bi
        lda cb
        sta CC0+WOFF,y
        lda cb+1
        sta CC1+WOFF,y
        lda cb+2
        sta CC2+WOFF,y
        lda cb+3
        sta CC3+WOFF,y
        lda cb+4
        sta CC4+WOFF,y
        lda cb+5
        sta CC5+WOFF,y
        lda cb+6
        sta CINK+WOFF,y
        lda cb+7
        sta CPAPER+WOFF,y
        jmp AsBack

SfxTab  .byte 0
SFX_RIFF  = * - SfxTab          ; a card slips past another
        .byte 8, 6, 3, 1,    8, 12, 2, 1,   0, 0, 0, 0
SFX_MOVE  = * - SfxTab
        .byte 12, 14, 6, 2,  0, 0, 0, 0
SFX_PICK  = * - SfxTab
        .byte 4, 29, 6, 5,   4, 23, 6, 5,   4, 19, 6, 9,   0, 0, 0, 0
SFX_TURN  = * - SfxTab          ; the card, turning
        .byte 12, 31, 4, 5,  12, 26, 5, 5,  12, 23, 5, 5,  12, 19, 6, 5,  12, 15, 6, 5,  12, 12, 7, 5
        .byte 4, 19, 8, 7,   4, 14, 8, 24,  4, 14, 3, 12,  0, 0, 0, 0

; ---------------------------------------------------------------- the spreads
; PlaceId: A = a place in the spread, from 0. Comes back in A and X as one of
; the ten places tools/readings.py names. Each spread has five in the list.
        SUBROUTINE
PlaceId clc
        ldx spread
        adc Fives,x
        tax
        lda SpreadAt,x
        tax
        rts
Fives   .byte 0, 5, 10, 15
        include "spreads.inc"

; ---------------------------------------------------------------- the QR code
; What must run while its bank of RAM is in the window, or another slice.
;   QrPut   A to the RAM at wp, and Y        QrTurn  the dots qmask of byte X, turned over
;   QrShow  the kernel, in the RAM           Peek    A = the byte at sptr, and Y, of slice dslice
        SUBROUTINE
QrPut   ldx #RAM_QR
        stx $3E
        sta (wp),y
        jmp AsBack
QrTurn  lda #RAM_QR
        sta $3E
        lda $F000,x
        eor qmask
        sta $F000+WOFF,x
        jmp AsBack
QrShow  lda #RAM_QR
        sta $3E
        jmp $F100               ; QrKern's copy
Peek    ldx dslice
        stx $3F
        lda (sptr),y
        ldx curslice
        stx $3F
        rts

; FarStr: 12 characters of the line at tptr, in slice dslice, to row trow.
; A = 0 the left half, 12 the right. A tick more than the kit's DrawStr.
        SUBROUTINE
FarStr  sta tcol
        clc
        adc tptr
        sta tptr
        bcc .n
        inc tptr+1
.n      lda #12
        sta tlen
        lda curslice
        pha
        lda dslice
        sta curslice
        sta $3F
        jsr DrawStr
        pla
        sta curslice
        sta $3F
        rts
