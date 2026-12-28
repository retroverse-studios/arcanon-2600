; reader.inc: the reader's last words, the kit's room 5. When the last card of
; three or five has been read, the reader looks at them all together: what most
; of them are, one thing more, and the card they add up to. The rules are in
; tools/reader.py, and the words.
;
; It is said a piece at a time, as a person would. Fire brings the rest at
; once, and fire again goes on to the whole reading. Left and right ask another
; reader, who looks at the same cards.

RHALVES = 22                    ; halves of lines in all
RBEATS  = 7
RFIXED  = 64                    ; IT ALL ADDS UP TO, in the second slice of a reader's words

        SUBROUTINE
RdInit  ldx #ROOM5_END-ROOM0-1
        lda #0
.z      sta ROOM0,x
        dex
        bpl .z
        stx rtwice              ; $FF
        ldx #22
.c      lda RdHue,x
        sta zc,x
        dex
        bpl .c
        lda #RFIXED
        sta rline+5
        lda #20
        sta rwait
        rts

        SUBROUTINE
RdWork  cmp #0
        bne .draw
        jsr Sound
        jsr Rand
        jsr RdInput
        jmp RdLook
.draw   lda rline               ; nothing to say until the cards have been looked at
        beq .out
        ldx rbeat
        lda rsay
        cmp RdUpTo,x
        bcs .out
        TIME_LEFT TEXT_TICKS+7
        bcc .out
        jsr RdSay
        jmp .draw
.out    rts

        SUBROUTINE
RdInput lda btnNew
        beq .wait
        bmi .fire
        lda #0                  ; RESET or SELECT: shuffle again
        sta place
        sta gone
        sta nextroom
.rts    rts
.fire   lda rbeat
        cmp #RBEATS
        bcs .on
        lda #RBEATS             ; the rest of it, now
        sta rbeat
        rts
.on     lda #2
        sta nextroom
        lda #SFX_MOVE
        jmp Play0
.wait   lda joyNew
        and #$C0
        bne .ask
        ldx rbeat
        cpx #RBEATS
        bcs .rts
        dec rwait
        bne .rts
        lda RdWait,x
        sta rwait
        inc rbeat
        lda #SFX_RIFF
        jmp Play0
.ask    ldx voice
        asl
        bcc .left
        inx
        cpx #READERS
        bcc .v
        ldx #0
        beq .v
.left   dex
        bpl .v
        ldx #READERS-1
.v      stx voice
        lda #5                  ; into this room again
        sta nextroom
        lda #SFX_PICK
        jmp Play0

; What is on the screen by each beat, and the frames after it: hello, the two
; remarks, IT ALL ADDS UP TO, the card, what it says, and the last line.
RdUpTo  .byte 0, 2, 6, 10, 12, 14, 18, RHALVES
RdWait  .byte 50, 130, 130, 60, 60, 90, 1

; RdLook: one card a frame, and then the words.
        SUBROUTINE
RdLook  ldx rcard
        ldy spread
        txa
        cmp SpreadN,y
        beq .words
        bcs .rts
        inc rcard
        lda took,x
        clc
        adc rall
        sta rall
        lda took,x
        lsr
        bcc .up
        inc rdown
.up     cmp #22
        bcs .minor
        inc rsuit               ; one of the 22
        ldx #0
        cmp #8
        bcc .part
        inx
        cmp #15
        bcc .part
        inx
.part   inc rpart,x
        clc
        adc rsum
        sta rsum
.rts    rts
.minor  sbc #22
        ldx #1
.suit   cmp #14
        bcc .got
        sbc #14
        inx
        bne .suit
.got    inc rsuit,x
        tay                     ; its number, from 0
        sec
        adc rsum
        sta rsum
        cpy #10
        bcc .number
        inc rface
        rts
.number tya
        and #7
        tax
        lda RdBit,x
        sta bi
        ldx #0
        cpy #8
        bcc .seen
        inx
.seen   and rseen,x
        beq .new
        sty rtwice
.new    lda bi
        ora rseen,x
        sta rseen,x
        rts

; Every card has been looked at. Y: the spread.
.words  inc rcard
        lda rall                ; hello
        lsr
        lsr
        lsr
        lsr
        and #3
        ora #60
        sta rline
        lda rsum                ; add it up
.add    cmp #23
        bcc .sum
        ldx #0
.ten    cmp #10
        bcc .digits
        sbc #10
        inx
        bne .ten
.digits stx bi
        adc bi
        bne .add
.sum    cmp #22
        bne .card
        lda #0                  ; 22 is the Fool
.card   sta rline+3
        asl
        asl
        sta rline+4             ; two lines each way up
        ldx #0                  ; what most of them are
        lda rsuit
        cmp SpreadN,y
        beq .big
.s      lda rsuit,x
        asl                     ; an odd number of cards, so never half
        cmp SpreadN,y
        bcs .most
        inx
        cpx #5
        bne .s
        beq .most
.big    lda rpart,x
        asl
        cmp SpreadN,y
        bcs .p
        inx
        cpx #3
        bne .big
.p      txa
        clc
        adc #6
        tax
.most   lda rall
        jsr RdPick
        sta rline+1
        ldx #0                  ; and the remark
        lda rdown
        beq .also
        inx
        cmp SpreadN,y
        beq .also
        ldx #4
        lda rface
        cmp #2
        bcs .also
        lda rtwice
        bmi .ways
        asl
        adc #40
        sta rline+2
        rts
.ways   ldx #2
        lda rdown
        asl
        cmp SpreadN,y
        bcs .also
        inx
.also   lda rall
        lsr
        lsr
        jsr RdPick
        sta rline+2
        rts

; RdPick: A = the line of way A (its low two bits) of saying X. Eight lines to an X.
        SUBROUTINE
RdPick  and #3
        sta bi
        txa
        asl
        asl
        ora bi
        asl
        rts

; RdSay: the next half of a line.
        SUBROUTINE
RdSay   lda rsay
        inc rsay
        lsr
        tay
        lda #0
        bcc .l
        lda #12
.l      sta bk                  ; which half
        lda RdRow,y
        sta trow
        lda RdSlice,y
        cmp #SL_TELL
        bcc .slice
        clc                     ; this reader's two slices
        adc voice
        adc voice
.slice  sta dslice
        ldx RdFrom,y
        lda rline,x
        clc
        adc RdAdd,y
        cpx #4                  ; what the card says: 39 readings to a slice
        bne .in
        cmp #78
        bcc .in
        sbc #78
        inc dslice
.in     tax
        lda RdLineLo,x
        sta tptr
        lda RdLineHi,x
        sta tptr+1
        lda bk
        jmp FarStr

RdRow   .byte 1, 10, 16, 25, 31, 40, 46, 52, 58, 65, 73
RdSlice .byte SL_TELL+1, SL_TELL, SL_TELL, SL_TELL+1, SL_TELL+1, SL_TELL+1, SL_NAMES, SL_READ, SL_READ, SL_TELL+1, SL_TELL+1
RdFrom  .byte 0, 1, 1, 2, 2, 5, 3, 4, 4, 5, 5
RdAdd   .byte 0, 0, 1, 0, 1, 0, 0, 0, 1, 1, 2
RdBit   .byte 1, 2, 4, 8, 16, 32, 64, 128
; By zone, three rows each: hello, the remarks, the adding up, the card and its words.
RdHue   .byte $0E,$0E,0, $2C,$2C,$2A,$2A,0, $5C,$5C,$5A,$5A,0, $88,$88, $CE,$CE, $CA,$CA,$CA,$CA, $1C, $1C
RdLineLo LINES 80, $F000, 24, <
RdLineHi LINES 80, $F000, 24, >
