; qr.inc: the reading as a QR code, for a phone to take to the web page. The
; kit's room 3. Slice 15, with the squares' places in slice 16. It is ASTRON's,
; with another message.
;
; tools/qr.py is the same thing in Python, and says how a code is made. The
; code of an empty message is copied to a bank of the cartridge's RAM. Then the
; message goes in, a byte at a time: each 1 in it turns one square over, and
; the block's correction bytes, in qec, take the byte in as well. So the code
; can be seen to settle.
;
; The message is 16 digits: the spread, and three for each of five cards. A
; card is its number times 2, and 1 more if it is upside down, so there is room
; for all 78. A place the spread does not have is 000. The first card has 200
; more for the warm reader, and 400 for the mysterious one.
;
; The squares are playfield, 4 dots wide and QR_LINES high, solid and dark on
; light, because a phone has to read them. The kernel runs from the RAM, beside
; the squares it reads: with them in the window no slice can be. It is taller
; than the kit's picture, so this room ends its picture-off work early.

QR_LINES = 5                    ; a square's height
QR_QUIET = 14                   ; light lines above and below
QR_EARLY = 8                    ; the picture starts this many turns of the timer early,
QR_OS    = 44                   ; and this is what is left for the work under it
QR_LIGHT = $0E
QR_DARK  = $80

qmargin = low                   ; turns of the timer to leave
qhalf   = rows                  ; 1: a byte's squares are still to turn

QR_CHUNK = 32
QR_DIGITS = 16
QS_BASE  = 0                    ; copy the empty code,
QS_KERN  = 1                    ; and the kernel
QS_DIGIT = 2                    ; the reading's digits,
QS_BITS  = 3                    ; as bits
QS_CODE  = 4                    ; the bytes, one at a time
QS_DONE  = 5
        org SL_QR * $800
        rorg $F000

        SUBROUTINE
QrInit  lda #0
        sta qstep
        sta qi
        sta qready
        lda #SFX_PICK
        jmp Play0

        SUBROUTINE
QrWork  tax
        beq .first
        lda nextroom            ; on the way out: the variables are another room's
        bpl .out
        ldx #0
        lda qstep               ; the code is there from half way through a frame, never sooner
        cmp #QS_CODE
        bcc .m
        lda #$80
        sta qready
        bne .m
.first  jsr Sound
        jsr QrInput
        lda nextroom
        bpl .out
        ldx qready
        beq .m
        ldx #QR_EARLY+4
.m      stx qmargin
.units  ldy qstep
        cpy #QS_DONE
        bcs .end
        lda INTIM
        bmi .end
        sec
        sbc qmargin
        bcc .end
        cmp QrNeed,y
        bcc .end
        jsr .do
        jmp .units
.end    lda qmargin             ; the first part, with a code on show: wait for the
        beq .out                ; same moment every frame, and stop the clock early
.w      lda INTIM
        cmp #QR_EARLY+2
        bne .w
        lda #1
        sta TIM64T
.out    rts
QrNeed  .byte 34, 34, 14, 14, 24           ; turns of the timer, for each qstep
.do     lda .hi,y
        pha
        lda .lo,y
        pha
        rts
.lo     .byte <(QrCopy-1), <(QrCopy-1), <(QrDigits-1), <(QrBits-1), <(QrByte-1)
.hi     .byte >(QrCopy-1), >(QrCopy-1), >(QrDigits-1), >(QrBits-1), >(QrByte-1)

; Fire: back to the whole reading, at the same line. RESET, SELECT: shuffle again.
        SUBROUTINE
QrInput lda btnNew
        beq .out
        ldy #2
        and #$03
        beq .go
        ldy #0
        sty place
        sty gone
        sty review
.go     sty nextroom
.out    rts

; ---------------------------------------------------------------- the pieces
        SUBROUTINE
QrCopy  lda #0
        sta wp
        lda #>($F000+WOFF)      ; the kernel goes a page on
        clc
        adc qstep
        sta wp+1
        ldy qi
.c      lda qstep
        bne .k
        lda QrBase,y
        bcc .p
        bcs .p
.k      lda QrKern,y
.p      jsr QrPut
        iny
        ldx qstep
        tya
        cmp .len,x
        beq .next
        and #QR_CHUNK-1
        bne .c
        sty qi
        rts
.next   lda #0
        sta qi
        inc qstep
        rts
.len    .byte QR_N*6, QrKernEnd-QrKern

; The digits: the spread from 1, then three for each card.
        SUBROUTINE
QrDigits
        inc qstep
        ldx spread
        inx
        stx qec
        lda SpreadN-1,x
        sta bi                  ; how many cards there are
        ldx #1                  ; the next digit
        lda #0
        sta bj                  ; the next place
.card   ldy bj
        lda #0
        cpy bi
        bcs .none
        lda took,y
.none   ldy #0
.h      cmp #100
        bcc .hd
        sbc #100
        iny
        bne .h
.hd     sty qec,x
        inx
        ldy #0
.t      cmp #10
        bcc .td
        sbc #10
        iny
        bne .t
.td     sty qec,x
        inx
        sta qec,x
        inx
        inc bj
        cpx #QR_DIGITS
        bcc .card
        lda voice               ; the reader, in the first card's hundreds
        asl
        adc qec+1
        sta qec+1
        rts

; The bits. First the message's own mark and how many digits, then three digits
; at a time, then nothing, to the end of the byte. qi: 0, then 1 and the digits done.
        SUBROUTINE
QrBits  ldx qi
        bpl .on
        jmp .last
.on     bne .three
        stx qk                  ; the byte of qv being filled
        lda #1 << (QR_VAR_BITS & 7)  ; its first bits never change
        ora #QR_VAR_HEAD
        sta qb
        lda #QR_DIGITS*4        ; 0001, and the count in ten bits
        sta bi
        lda #$10
        sta bj
        ldy #14
        inc qi
        bne .add
.three  dex
        lda #0
        sta bi
        sta bj
        cpx #QR_DIGITS
        bcc .d
        ldy #4                  ; no more: four noughts
        lda #$FF
        sta qi
        bne .add
.d      lda bi                  ; ten times what there is
        asl
        rol bj
        sta bk
        ldy bj
        asl
        rol bj
        asl
        rol bj
        clc
        adc bk
        sta bi
        tya
        adc bj
        sta bj
        lda bi
        clc
        adc qec,x
        sta bi
        bcc .nc
        inc bj
.nc     inx
        cpx #QR_DIGITS
        bcs .short
        txa                     ; a third digit?
        sec
        sbc qi
        cmp #2
        bne .d
        ldy #10
        bne .shift
.short  txa                     ; one, two or three
        sec
        sbc qi
        tay
        lda .bits,y
        tay
.shift  inx
        stx qi
        sty bk                  ; the first bit to the top
        lda #16
        sec
        sbc bk
        tax
.s      asl bi
        rol bj
        dex
        bne .s
.add    asl bi
        rol bj
        rol qb
        bcc .same
        ldx qk
        lda qb
        sta qv,x
        inc qk
        lda #1                  ; a 1 comes out of the top when eight have gone in
        sta qb
.same   dey
        bne .add
        rts
.last   lda qb                  ; and more, to the end of the byte
        cmp #1
        beq .even
.y      asl
        bcc .y
        ldx qk
        sta qv,x
.even   lda #0
        sta qk
        sta qi
        sta qhalf
        inc qstep
        ldx #QR_EC-1
.c      sta qec,x
        dex
        bpl .c
        rts
.bits   .byte 4, 7, 10

; Half of the work on one byte, qk of the message or of the correction: qhalf is
; 1 when the correction has it, and its squares are still to turn.
        SUBROUTINE
QrByte  dec qhalf
        beq .turn
        lda #1
        sta qhalf
        ldx qk
        cpx #QR_BLOCK
        bcc .data
        lda qec-QR_BLOCK,x
        sta qb
        rts
.data   lda QrData,x
        cpx #QR_VAR
        bcc .got
        cpx #QR_VAR+QR_VARS
        bcs .got
        lda qv-QR_VAR,x
.got    pha
        eor qec                 ; into the correction bytes: down one, and add the
        tax                     ; generator times what fell off
        lda QrLog,x
        sta bi
        stx bj
        ldx #0
.r      lda #0
        ldy bj
        beq .none
        lda QrGen,x
        clc
        adc bi
        adc #0                  ; less 255, if it is over
        tay
        lda QrExp,y
.none   cpx #QR_EC-1
        beq .top
        eor qec+1,x
        sta qec,x
        inx
        bne .r
.top    sta qec,x
        pla
        sta qb
        rts
.turn
        lda #SL_QRPATH
        sta dslice
        lda qk                  ; eight places a byte
        sta sptr
        lda #0
        asl sptr
        rol
        asl sptr
        rol
        asl sptr
        rol
        ora #>QrWhere
        sta sptr+1
        sta bj
        ldy #0
.b      asl qb
        bcc .no
        lda bj
        sta sptr+1
        jsr Peek
        sta bi
        lda sptr
        pha
        clc
        adc #<QrBit
        sta sptr
        lda bj
        adc #>(QrBit-QrWhere)
        sta sptr+1
        jsr Peek
        sta qmask
        pla
        sta sptr
        ldx bi
        sty bi
        jsr QrTurn
        ldy bi
.no     iny
        cpy #8
        bne .b
        inc qk
        lda qk
        cmp #QR_BYTES
        bcc .out
        inc qstep
        lda #SFX_TURN
        jmp Play0
.out    and #3
        bne .q
        lda #SFX_RIFF
        jmp Play0
.q      rts

; ---------------------------------------------------------------- the picture
        SUBROUTINE
QrKernel
        lda nextroom            ; on the way out, the variables are another room's
        and qready              ; $80 when there is a code. This has to be quick: the picture is a few cycles away
        bmi .q
        jmp AsKernel            ; nothing yet: the kit's picture, which is empty
.q      jmp QrShow

; Copied to $F100 of the RAM and run there: nothing in it names a place of its own.
QrKern  lda #QR_DARK
        sta COLUPF
        ldx #QR_QUIET
        lda #QR_LIGHT
        sta WSYNC
        sta COLUBK
.above  sta WSYNC
        dex
        bne .above
        ldy #QR_N-1
.row    ldx #QR_LINES
.line   sta WSYNC
        lda $F000,y             ; 4
        sta PF0                 ; 7
        lda $F000+QR_N,y        ; 11
        sta PF1                 ; 14
        lda $F000+QR_N*2,y      ; 18
        sta PF2                 ; 21
        lda $F000+QR_N*3,y      ; 25
        nop
        nop                     ; 29
        sta PF0                 ; 32: after the left side's has gone by
        lda $F000+QR_N*4,y      ; 36
        bit bi                  ; 39
        sta PF1                 ; 42
        lda $F000+QR_N*5,y      ; 46
        nop
        nop                     ; 50
        sta PF2                 ; 53
        dex                     ; 55
        bne .line               ; 58
        dey
        bpl .row                ; 62
        sta WSYNC
        lda #0
        sta PF0
        sta PF1
        sta PF2
        ldx #QR_QUIET-1
.below  sta WSYNC
        dex
        bne .below
        sta WSYNC
        stx COLUBK
        lda #2
        sta VBLANK
        lda #QR_OS
        sta TIM64T
        jmp Overscan+9          ; the kit's work, with this timer in place of its own
QrKernEnd

        include "qr_base.inc"
        ALIGN 256
        include "qr_logs.inc"
