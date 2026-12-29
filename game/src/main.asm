; County Seat. Two towns on a land of 10 lots by 8. Each player marks lots
; with a cursor; the town builds on them by itself, and where the towns meet
; the stronger takes lots from the weaker.
;
; The lab kit gives the frame and the controls. The picture is this
; cartridge's own (fixed.inc, from the colour look test: TECHNIQUE.md there).
; The rules are the Python version's, ../model/game.py, and the tests play
; both and compare them.

        processor 6502

SLICES          = 16            ; 32K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 0, where the kit starts: the game
SL_LANDS        = 1             ; three slices of lands, 85 in each
SL_DRAW         = 4             ; drawing a lot and the bars
SL_MONTH        = 5             ; the month's sums
SL_RIVAL        = 6             ; the computer rival's choosing
SL_TITLE        = 7             ; the title and the options: their picture
SL_OPTS         = 8             ;   and their choices, the sound, and the report card's sums
SL_CARD         = 9             ; the report card's picture
SL_AFTER        = 10            ;   and its sums, and the game shown again
SL_PACK         = 11            ; the report of the game (pack.inc),
SL_MESS         = 12            ;   as a QR code's message (message.inc),
SL_CODE         = 13            ;   and the screen that shows it (code.inc)

KIT_NO_MULTIPLY     = 1         ; parts of the kit this cartridge does not use
KIT_NO_CELLS        = 1
KIT_NO_HELP         = 1
KIT_NO_DOTS         = 1
KIT_SCANLINES       = 1
KIT_KEEP_SELECT     = 1         ; SELECT is the next land

        include "kit_defs.inc"
        include "menunum.inc"
        include "send.inc"

; FAR slice, routine: call a routine in another slice. It is given nothing
; in the registers and gives nothing back in them.
        MAC FAR
        lda #<{2}
        sta rp
        lda #>{2}
        sta rp+1
        ldy #{1}
        jsr Far
        ENDM

ROOM_PLAY       = 0
ROOM_CODE       = 1             ; the report's QR code. The kit does not start this one: card.inc goes to it
RAM_DL          = 1             ; the RAM bank the board's lines and the bars are read from
RAM_DL2         = 2             ; the lines with the two towns' changed over, for a filled picture
RAM_G           = 3             ; the game: a byte a lot, three times over
DL              = $F000         ; 768 bytes: 2 towns, 6 playfield bytes, 64 rows
DLW             = $F400
HUD             = $F300         ; the bars: 6 playfield bytes, 16 apart, a byte a band
HUDW            = $F700
G0              = $F000         ; the game's RAM
G0W             = $F400
G_LOT           = 0             ; where in it: the lots (see play.inc)
G_EXT           = 80            ;   months safe from being taken, months rallied
G_LAND          = 160           ;   the land under each
MS_MONEY        = 3             ; the passes of the month's sums that hold pbuf (month.inc)
MS_PAY          = 4
NLOTS           = 80
MENU_TICKS      = 47            ; drawing a piece of the title and options
BANNER_STEPS    = 18            ; pieces the words at the end of the game are drawn in
POINTER_BAND    = 5             ; the band of the bars with the pointers over the tools

COL_WEST        = $1C           ; yellow
COL_EAST        = $98           ; blue
COL_MARK        = $0E           ; the cursor, the line under a crossroads, the time
BW_WEST         = $0E           ; with the TV type switch at black and white
BW_EAST         = $06
BW_MARK         = $0A

; Variables. The first few are used by routines in the fixed slice.
        org ROOMZP
pbuf    ds 16                   ; a lot on its way to the lines: 8 rows western, 8 eastern.
                                ;   Between times, anybody's scratch
preg    ds 1                    ; which of the six playfield bytes it is in
prow    ds 1                    ; its row of lots, times 8
pkeep   ds 1                    ; the bits of that byte that are another lot's
pcnt    ds 1
pbank   ds 1                    ; the bank PutLot writes
dlbank  ds 1                    ; the bank this frame's picture is read from
rp      ds 2
colW    ds 1                    ; this frame's colours. 0 while the board is being laid out
colE    ds 1
colN    ds 1
hudW    ds 1                    ; the bars' colours: the towns', never changed over
hudE    ds 1
hudstop ds 1
        include "zp.inc"
PLAYZP_END
        IF PLAYZP_END > $F4
            ECHO "the variables leave under 12 bytes for the stack"
            ERR
        ENDIF
ZPEND   = PLAYZP_END
        include "code_zp.inc"
        ECHO "variables:", [$F4 - PLAYZP_END]d, "bytes free"

        seg code

        org SL_MENU * $800
        rorg $F000
        include "play.inc"
        include "grid.inc"
        include "prices.inc"
        ECHO "slice 0, the game:", [$F800 - *]d, "bytes free"

        org SL_LANDS * $800
        rorg $F000
        include "lands0.inc"
        org [SL_LANDS + 1] * $800
        rorg $F000
        include "lands1.inc"
        org [SL_LANDS + 2] * $800
        rorg $F000
        include "lands2.inc"

        org SL_DRAW * $800
        rorg $F000
        include "draw.inc"
        include "glyphs.inc"
        include "bars.inc"
        include "banner.inc"
        ECHO "slice 4, drawing:", [$F800 - *]d, "bytes free"

        org SL_MONTH * $800
        rorg $F000
        include "month.inc"
        include "months.inc"
        ECHO "slice 5, the month:", [$F800 - *]d, "bytes free"

        org SL_RIVAL * $800
        rorg $F000
        include "rival.inc"
        include "grid6.inc"
        ECHO "slice 6, the rival:", [$F800 - *]d, "bytes free"

        org SL_TITLE * $800
        rorg $F000
        include "menu.inc"
        include "menutext.inc"
        ECHO "slice 7, the title:", [$F800 - *]d, "bytes free"

        org SL_OPTS * $800
        rorg $F000
        include "opts.inc"
        include "sound.inc"
        include "concede.inc"
        include "named.inc"
        ECHO "slice 8, the options:", [$F800 - *]d, "bytes free"

        org SL_CARD * $800
        rorg $F000
        SUBROUTINE
CardKernel
        TSCREEN Card, Ctx
        include "cardtext.inc"
        ECHO "slice 9, the report card:", [$F800 - *]d, "bytes free"
      IF CardKernel != TitleKernel
        ECHO "the two screens of words must start at the same place"
        ERR
      ENDIF

        org SL_AFTER * $800
        rorg $F000
        include "card.inc"
        ECHO "slice 10, after the game:", [$F800 - *]d, "bytes free"

        org SL_PACK * $800
        rorg $F000
        include "pack.inc"

        org SL_MESS * $800
        rorg $F000
        include "message.inc"

        org SL_CODE * $800
        rorg $F000
        include "code.inc"

        org [SL_CODE + 1] * $800
        rorg $F000
        ds (SLICES - SL_CODE - 2) * $800, $FF

        include "kit_fixed.inc"
