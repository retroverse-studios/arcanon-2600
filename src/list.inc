; list.inc: the whole reading on one page. The kit's room 2.
;
; A place and its card on two lines, for each place in the spread. Up and down
; choose one, and fire looks at the card again. The last two lines are the code
; for a phone, and shuffling again.
; Yes or no has its answer here: how many of the three cards came up the right
; way. Three cards are as fair a coin as any.

LSAY    = 28                    ; halves of lines in all
LV      = 5*2                   ; the line the answer starts at,
LB      = LV+2                  ; and the line at the bottom

        SUBROUTINE
LsInit  ldx #ROOM2_END-ROOM0-1
        lda #0
.z      sta ROOM0,x
        dex
        bpl .z
        ldx spread
        ldy SpreadN,x
.y      lda took-1,y
        lsr                     ; carry: upside down
        bcs .n
        inc lyes
.n      dey
        bne .y
        lda review
        beq .out
        lda at                  ; back from a card: the same line
        sta lsel
.out    rts

        SUBROUTINE
LsWork  cmp #0
        bne .draw
        jsr Sound
        jsr Rand
        jsr LsInput
        jsr LsCols
.draw   lda ldraw
        cmp #LSAY
        bcs .out
        TIME_LEFT TEXT_TICKS+6
        bcc .out
        jsr LsSay
        jmp .draw
.out    rts

        SUBROUTINE
LsInput lda btnNew
        beq .stick
        bpl .again              ; RESET or SELECT
        ldx lsel
        txa
        ldy spread
        cmp SpreadN,y
        beq .send
        bcs .again
        stx at                  ; look at it again
        lda took,x
        sta pick
        lda #1
        sta review
        sta nextroom
        lda #SFX_PICK
        jmp Play0
.send   stx at                  ; the code comes back to this line
        lda #1
        sta review
        lda #3
        sta nextroom
        rts
.again  lda #0
        sta place
        sta gone
        sta review
        sta nextroom
.out    rts
.stick  lda joyNew
        and #$30
        beq .out
        ldy spread
        ldx lsel
        and #$20
        beq .up
        txa                     ; down
        inx
        cmp SpreadN,y           ; carry: past the cards, unless on the phone's line
        beq .set
        bcc .set
        ldx #0
        beq .set
.up     dex
        bpl .set
        ldx SpreadN,y
        inx
.set    stx lsel
        lda #SFX_MOVE
        jmp Play0

; LsCols: four zones to a place: two its name, two its card's.
        SUBROUTINE
LsCols  ldx #Z_SAY-1
.z      txa
        lsr
        lsr
        sta bi                  ; whose zone
        ldy spread
        cmp SpreadN,y
        lda #$CE                ; the answer
        bcs .put
        txa
        and #2
        lsr
        tay
        lda bi
        cmp lsel
        bne .n
        iny
        iny
.n      lda .hue,y
.put    sta zc,x
        dex
        bpl .z
        ldy spread              ; the two lines at the bottom
        lda lsel
        sec
        sbc SpreadN,y
        ldx #$08                ; the one you are on is yellow
        stx zc+Z_SAY
        stx zc+Z_SAY+1
        bcc .rts
        tax                     ; 0 or 1
        lda #$1C
        sta zc+Z_SAY,x
.rts    rts
.hue    .byte $76, $8A, $2C, $0E ; the place, the card, and both when chosen

; LsSay: the next half of a line, or nothing if this spread has no such line.
        SUBROUTINE
LsSay   lda ldraw
        inc ldraw
        lsr
        tay                     ; the line
        lda #0
        bcc .l
        lda #12
.l      sta bk                  ; which half
        lda LRow,y
        sta trow
        cpy #LV
        bcs .own
        tya
        lsr                     ; the place. Carry: its card's name
        tax
        php
        ldy spread
        cmp SpreadN,y
        bcs .none
        lda #SL_NAMES
        sta dslice
        lda took,x
        plp
        bcc .place
        lsr
        tay
        lda LNameLo,y
        sta tptr
        lda LNameHi,y
        jmp .go
.none   plp
.out    rts
.place  lsr                     ; carry: upside down
        php
        lda #SL_LIST
        sta dslice
        txa
        jsr PlaceId
        plp
        rol
        tay
        lda LPlaceLo,y
        sta tptr
        lda LPlaceHi,y
        jmp .go
.own    lda #SL_LIST
        sta dslice
        cpy #LB
        bcs .b
        lda spread              ; the answer
        cmp #3
        bne .out
        lda lyes
        asl
        sta bi
        tya                     ; LV and LV+1 are even and odd
        and #1
        ora bi
        tay
        bpl .o
.b      tya
        sec
        sbc #LB-8
        tay
.o      lda LOwnLo,y
        sta tptr
        lda LOwnHi,y
.go     sta tptr+1
        lda bk
        jmp FarStr

LRow    .byte 1, 7, 13, 19, 25, 31, 37, 43, 49, 55
        .byte 43, 49, 65, 73
LNameLo LINES 78, Names, 24, <
LNameHi LINES 78, Names, 24, >
LPlaceLo LINES 26, PlaceNames, 24, <
LPlaceHi LINES 26, PlaceNames, 24, >
LOwnLo  LINES 10, ListSay, 24, <
LOwnHi  LINES 10, ListSay, 24, >
        include "list_words.inc"
        include "places.inc"
