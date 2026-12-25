; ARCANON for the Atari 2600: think of a question, shuffle, and turn over a card
; for each place in a spread.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices with 1K
; banks of RAM. The table, where cards are shuffled and picked, is the kit's
; room 0. A card, large, is room 1, with a kernel of its own in the fixed
; slice. The whole reading, on one page, is room 2, and the QR code that takes it
; to a phone is room 3. tools/data.py makes the
; pictures and the words.

        processor 6502

SLICES          = 32            ; 64K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 0: the table
SL_TABLE        = 1             ; its picture
SL_CARD         = 2             ; room 1: a card
SL_DECK         = 3             ; to 8: the cards' pictures, four to a slice, and the back after the 22
SL_READ         = 9             ; to 13: the readings, 42 to a slice
SL_NAMES        = 13            ; and after the last of them the names of the cards and the places
SL_LIST         = 14            ; room 2: the whole reading
SL_QR           = 15            ; room 3: the QR code,
SL_QRPATH       = 16            ; and where its squares are
RAM_CARD        = 1             ; the RAM bank a card is shown from,
RAM_QR          = 2             ; and the QR code's

KIT_SCANLINES   = 1             ; a picture that does not flicker
KIT_NO_MULTIPLY = 1
KIT_NO_MULSA    = 1
KIT_NO_CELLS    = 1
KIT_NO_DOTS     = 1
KIT_NO_HELP     = 1
KIT_KEEP_SELECT = 1

        include "kit_defs.inc"

        org ROOMZP
        include "game_zp.inc"
ZPEND
        IF ZPEND > $F4
            ECHO "the variables leave under 12 bytes for the stack"
            ERR
        ENDIF

        seg code

        org SL_MENU * $800
        rorg $F000
        include "table.inc"
        ECHO "slice 0, the table:", [$F800 - *]d, "bytes free"

        org SL_TABLE * $800
        rorg $F000
        include "table_pic.inc"
        ECHO "slice 1, its picture:", [$F800 - *]d, "bytes free"

        org SL_CARD * $800
        rorg $F000
        include "card.inc"
        ECHO "slice 2, a card:", [$F800 - *]d, "bytes free"

        include "cards.inc"     ; these two set their own slices
        include "readings.inc"
        ECHO "slice 13, the last of the words:", [$F800 - *]d, "bytes free"

        org SL_LIST * $800
        rorg $F000
        include "list.inc"
        ECHO "slice 14, the reading:", [$F800 - *]d, "bytes free"

        include "qr.inc"
        ECHO "slice 15, the QR code:", [$F800 - *]d, "bytes free"
        org SL_QRPATH * $800
        rorg $F000
        include "qr_path.inc"
        ECHO "slice 16, its squares:", [$F800 - *]d, "bytes free"

        SUBROUTINE              ; the kit's local labels start afresh
        include "kit_fixed.inc"
