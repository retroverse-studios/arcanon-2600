; ARCANON for the Atari 2600: think of a question, shuffle, and turn over a card
; for each place in a spread.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices with 1K
; banks of RAM. The table, where cards are shuffled and picked, is the kit's
; room 0. A card, large, is room 1, with a kernel of its own in the fixed
; slice. The whole reading, on one page, is room 2, and the QR code that takes it
; to a phone is room 3. The title screen is room 4. Before the whole reading
; of three or five cards comes the reader, room 5, who sums them up. tools/data.py
; makes the pictures and the words.

        processor 6502

SLICES          = 64            ; 128K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 0: the table
SL_TABLE        = 1             ; its picture
SL_CARD         = 2             ; room 1: a card
SL_DECK         = 3             ; to 22: the cards' pictures, four to a slice, and the back after the 78
SL_READ         = 23            ; to 38: the readings, 39 to a slice, four slices to a kind
SL_NAMES        = 39            ; the names of the cards
SL_LIST         = 40            ; room 2: the whole reading, and the names of the places
SL_QR           = 41            ; room 3: the QR code,
SL_QRPATH       = 42            ; and where its squares are
SL_TITLE        = 43            ; room 4: the title, with its picture
SL_PAST         = 44            ; to 47: a fifth kind of reading, the past
SL_READER       = 48            ; room 5: the reader,
SL_TELL         = 49            ; to 54: what the reader says, two slices for each of three readers
RAM_CARD        = 1             ; the RAM bank a card is shown from,
RAM_QR          = 2             ; and the QR code's
SL_HOW          = 55            ; room 6: how it works, on one page
ROOMTAB_SLICE   = SL_HOW        ; the kit's table of rooms is there too, because the fixed slice is full
ROOM_HOW        = 6
HOW_BACK        = 4             ; the title's room, where it goes back to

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
        ECHO "slice 39, the names:", [$F800 - *]d, "bytes free"

        org SL_LIST * $800
        rorg $F000
        include "list.inc"
        ECHO "slice 40, the reading:", [$F800 - *]d, "bytes free"

        include "qr.inc"
        ECHO "slice 41, the QR code:", [$F800 - *]d, "bytes free"
        org SL_QRPATH * $800
        rorg $F000
        include "qr_path.inc"
        ECHO "slice 42, its squares:", [$F800 - *]d, "bytes free"

        org SL_TITLE * $800
        rorg $F000
        include "title.inc"
        ECHO "slice 43, the title:", [$F800 - *]d, "bytes free"

        include "past.inc"
        org SL_READER * $800
        rorg $F000
        include "reader.inc"
        ECHO "slice 48, the reader:", [$F800 - *]d, "bytes free"
        include "reader_words.inc"
        ECHO "slice 54, the reader's words:", [$F800 - *]d, "bytes free"

        org SL_HOW * $800
        rorg $F000
        include "how.inc"
        ALIGN 256               ; the table in one page: a read across two takes a cycle more
        include "cart_rooms.inc"
        ECHO "slice 55, how it works:", [$F800 - *]d, "bytes free"

        SUBROUTINE              ; the kit's local labels start afresh
        include "kit_fixed.inc"
