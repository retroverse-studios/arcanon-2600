; title.inc: the title screen, the kit's room 4. The Fool looks over a fan of
; cards while the dog wags its tail. tools/title.py draws it.
;
; The table sends the player here at power on, and after two minutes with
; nothing touched. Left and right choose the reader. Fire runs a rainbow through the cards, and the table is next.
; The eyes and the tail are a few rows each, copied over the picture just after
; it has been shown.

TI_COL_TICKS = 42               ; a column of 80 rows
TI_BIT_TICKS = 12               ; the eyes' 8 rows, or the tail's 16
TI_SAY_FRAMES = 200             ; how long a line of words stays
TI_RAIN = 40                    ; frames after fire before the light goes
TI_ZONES = 23

        SUBROUTINE
TiInit  ldx #ROOM4_END-ROOM0-1
        lda #0
.z      sta ROOM0,x
        dex
        bpl .z
        sta sfx
        sta sfx+1
        sta sfxt
        sta sfxt+1
        lda #12
        sta icols
        lda #4
        sta ihalf
        lda #TI_LOOKS-1         ; the first look is next
        sta istep
        rts

        SUBROUTINE
TiWork  cmp #0
        bne .draw
        jsr Sound
        jsr Rand                ; the dice turn here too
        jsr TiInput
        jmp TiColours
.draw   lda icols
        beq .words
        TIME_LEFT TI_COL_TICKS
        bcc .out
        jsr TiCol
        jmp .draw
.words  lda ihalf
        beq .bit
        TIME_LEFT TEXT_TICKS+4
        bcc .out
        jsr TiSay
        jmp .words
.bit    lda ibits
        beq .out
        TIME_LEFT TI_BIT_TICKS
        bcc .out
        jsr TiBit
        jmp .bit
.out    rts

; ---------------------------------------------------------------- the controls, and time
        SUBROUTINE
TiInput lda icols               ; not while it is dark
        ora imode
        bne .going
        lda btnNew              ; fire, RESET or SELECT
        beq .wait
        inc imode
        lda #SFX_TURN
        jmp Play0
.going  lda imode
        beq .out
        cmp #TI_RAIN
        bcs .shut
        inc imode
        rts
.shut   lda iris
        beq .gone
        dec iris
        rts
.gone   sta nextroom            ; 0: the table
.out    rts

.wait   lda joyNew              ; down: how it works
        and #$20
        beq .stay
        lda #ROOM_HOW
        sta nextroom
        rts
.stay   lda joyNew
        and #$C0
        beq .time
        ldx voice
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
        txa
        clc
        adc #TI_SAYS+1
        sta isay                ; the first line says who, and then takes turns again
        lda #0
        sta iwait
        lda #4
        sta ihalf
        lda #SFX_MOVE
        jsr Play0
.time   inc itick
        lda iris                ; the light comes up
        cmp #TI_ZONES
        bcs .say
        lda itick
        lsr
        bcs .say
        inc iris
.say    inc iwait
        lda iwait
        cmp #TI_SAY_FRAMES
        bcc .eyes
        lda #0
        sta iwait
        lda #2                  ; the first line's two halves
        sta ihalf
        ldx isay
        inx
        cpx #TI_SAYS
        bcc .s
        ldx #0
.s      stx isay
.eyes   lda ilook
        beq .next
        dec ilook
        jmp .tail
.next   ldx istep
        inx
        cpx #TI_LOOKS
        bcc .l
        ldx #0
.l      stx istep
        lda TiLook,x
        sta ieye
        lda TiLong,x
        sta ilook
        lda #3
        sta ibits
.tail   lda itick               ; two seconds still, and two of wagging
        bpl .done
        and #7
        bne .done
        lda itail
        eor #1
        sta itail
        lda #3
        sta ibits
.done   rts

; ---------------------------------------------------------------- colour
; The zones light from the ground up, and the name last. After fire a rainbow
; runs through the scene.
        SUBROUTINE
TiColours
        ldx #TI_ZONES-1
.z      txa
        clc
        adc iris
        cmp #TI_ZONES
        lda #0
        bcc .put
        lda imode
        beq .own
        cpx #Z_CARDS
        bcc .own
        cpx #Z_SAY
        bcs .own
        lsr
        sta bi
        txa
        adc bi
        asl
        asl
        asl
        asl
        ora #$0A
        bne .put
.own    lda TiHue,x
.put    sta zc,x
        dex
        bpl .z
        lda zc+Z_SAY            ; the upper line, once it is lit: white, or yellow for what the stick does
        beq .out
        ldx isay
        lda TiInk,x
        sta zc+Z_SAY
.out    rts

; ---------------------------------------------------------------- drawing
        SUBROUTINE
TiCol   dec icols
        ldx icols
        lda TiColLo,x
        sta sptr
        lda TiColHi,x
        sta sptr+1
        lda #0
        sta low
        lda #79
.go     sta rows
        lda #SL_TITLE
        sta dslice
        jmp AsCol

; TiBit: 2 the tail, 1 and 0 a column of the eyes.
TiBit   dec ibits
        ldx ibits
        cpx #2
        beq .tail
        stx bi
        lda ieye
        asl
        ora bi
        tay
        lda TiEyeLo,y
        sta sptr
        lda TiEyeHi,y
        sta sptr+1
        txa
        clc
        adc #TI_EYE_COL
        tax
        lda #TI_EYE_LOW
        sta low
        lda #TI_EYE_ROWS-1
        bne .go
.tail   ldy itail
        lda TiTailLo,y
        sta sptr
        lda TiTailHi,y
        sta sptr+1
        ldx #TI_TAIL_COL
        lda #TI_TAIL_LOW
        sta low
        lda #TI_TAIL_ROWS-1
        bne .go

; TiSay: ihalf 4, 3: the line that says what fire does; 2, 1: the one that changes.
        SUBROUTINE
TiSay   dec ihalf
        ldx ihalf
        ldy #TI_SAYS
        lda #73
        cpx #2
        bcs .r
        ldy isay
        lda #65
.r      sta trow
        lda TiSayLo,y
        sta tptr
        lda TiSayHi,y
        sta tptr+1
        lda #SL_TITLE
        sta dslice
        txa
        and #1
        beq .left
        lda #12
.left   jmp FarStr

TiColLo LINES 12, TiPic, 80, <
TiColHi LINES 12, TiPic, 80, >
TiEyeLo LINES 8, TiEyes, TI_EYE_ROWS, <
TiEyeHi LINES 8, TiEyes, TI_EYE_ROWS, >
TiTailLo LINES 2, TiTails, TI_TAIL_ROWS, <
TiTailHi LINES 2, TiTails, TI_TAIL_ROWS, >
TiSayLo LINES TI_SAYS+1+READERS, TiWords, 24, <
TiSayHi LINES TI_SAYS+1+READERS, TiWords, 24, >
        include "title_pic.inc"
