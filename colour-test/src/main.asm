; County Seat, the colour look test: the land of 10 lots by 8, the full
; width of the screen, each lot a letter of playfield blocks in its town's
; colour. The lab kit gives the frame, the controls and the two lines of
; text; the board's 128 lines are drawn by a routine of this cartridge's.
; It is here to be looked at, beside the one-colour look test.

        processor 6502

SLICES          = 16            ; 32K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 0, where the kit starts: the board

KIT_NO_MULTIPLY     = 1         ; parts of the kit this cartridge does not use
KIT_NO_CELLS        = 1
KIT_NO_HELP         = 1
KIT_NO_DOTS         = 1
KIT_SCANLINES       = 1         ; the kit's text is steady, with scanlines
KIT_KEEP_SELECT     = 1         ; SELECT changes what is on a lot

        include "kit_defs.inc"

ROOM_BOARD      = 0
RAM_DL          = 1             ; the RAM bank the board's lines are read from
RAM_DL2         = 2             ; the same with the two towns' lines changed over, for filled letters
DL              = $F000         ; 768 bytes: 2 towns, 6 playfield bytes, 64 rows
DLW             = $F400         ; the same, to write
BRD             = $F300         ; and the board, a byte a lot
BRDW            = $F700
NLOTS           = 80

COL_WEST        = $1C           ; yellow
COL_EAST        = $98           ; blue
COL_MARK        = $0E           ; the cursor, and the line under a crossroads
BW_WEST         = $0E           ; with the TV type switch at black and white
BW_EAST         = $06
BW_MARK         = $0A

; Variables. The first few are used by routines in the fixed slice.
        org ROOMZP
pbuf    ds 16                   ; a lot on its way to the lines: 8 rows western, 8 eastern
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
        include "rooms/board_zp.inc"
BOARDZP_END
        IF BOARDZP_END > $F4
            ECHO "the room's variables leave under 12 bytes for the stack"
            ERR
        ENDIF
ZPEND   = BOARDZP_END

        seg code

        org SL_MENU * $800
        rorg $F000
        include "rooms/board.inc"
        include "glyphs.inc"
        include "sample.inc"
        ECHO "slice 0, the board:", [$F800 - *]d, "bytes free"

        org 1 * $800
        rorg $F000
        ds (SLICES - 2) * $800, $FF

        include "kit_fixed.inc"
