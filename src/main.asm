; ARCANON for the Atari 2600: shuffle, pick a card, and turn it over.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices with 1K
; banks of RAM. The table, where cards are shuffled and picked, is the kit's
; room 0. A card, large, is room 1, with a kernel of its own in the fixed
; slice. tools/data.py makes the pictures and the words.

        processor 6502

SLICES          = 16            ; 32K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 0: the table
SL_TABLE        = 1             ; its picture
SL_CARD         = 2             ; room 1: a card
SL_DECK         = 3             ; the cards' pictures, four to a slice
RAM_CARD        = 1             ; the RAM bank a card is shown from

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

        org SL_DECK * $800
        rorg $F000
        include "cards.inc"
        ECHO "slice 3, the deck:", [$F800 - *]d, "bytes free"

        SUBROUTINE              ; the kit's local labels start afresh
        include "kit_fixed.inc"
