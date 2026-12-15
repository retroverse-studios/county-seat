; The game's variables.
Q_SIZE  = 6
TMP     ds 1
TMPX    ds 1
FR      ds 1                    ; counts frames
SV      ds 1                    ; a lot's byte
LD      ds 1                    ; the land under it
PP      ds 1                    ; the lot being drawn
FREV    ds 1                    ; bit 7: its blocks are stored right to left
FHIGH   ds 1                    ; bit 7: in the high four bits
MW      ds 1                    ; $FF: it has lines of the western town's colour
ME      ds 1                    ; and of the eastern's

OPT     ds 1                    ; the options. Bit 7: two players. Bit 6: game B. Bits 0, 1: the
                                ;   computer rival, 0 easy, 1 normal, 2 hard
GS      ds 1                    ; 0 the land is being read, 1 the towns founded, 2 play, 3 to 5
                                ;   over, 6 the title and options (menu.inc)
LANDN   ds 1                    ; which land, 1 to 255
LSL     ds 1                    ; the slice it is in
LN      ds 1                    ; reading it: the next of its 20 bytes
MS      = LSL                   ; once the game is on: the month's sums. 0: none are being done
MI      = LN                    ;   and the next lot of the pass they are at
DP      ds 1                    ; drawing the whole board: the next lot. 80: done
HUDN    ds 1                    ; drawing the bars: the next band. 14: done
QN      ds 1                    ; lots waiting to be drawn again
Q       ds Q_SIZE

CUR     ds 2                    ; each town's cursor: a lot. West, then east
TOOL    ds 2                    ; what its fire builds: 0 house, 1 shop, 2 works, 3 hall
MONEY   ds 2
HALLS   ds 2                    ; halls it has, built or only marked
PEOPLE  ds 2                    ; what counts at the end
DICE    ds 2                    ; the shift register chance comes from
MONTH   ds 1
TICK    ds 1                    ; frames into the month
SHORT   ds 1                    ; bit 0, bit 1: that town could not pay this month. And, kept
                                ;   from game to game, the settings: bit 7 fog, bit 6 a filled
                                ;   picture, bit 5 no sound
SETS    = SHORT
PEND    ds 2                    ; a lot each town marked while the month's sums were being done. $FF: none
TBAR    ds 1                    ; blocks of time left, each way from the middle: 20 to 0

BLINK   ds 1                    ; the cursor shows while bit 4 is 0
RPT     ds 2                    ; frames until a held stick moves again
SND     ds 1                    ; frames of sound left
PB      ds 2                    ; fire last frame. Bit 7: it was held. Bit 6: this press has
                                ;   chosen a tool, so it marks nothing
PJ1     ds 1                    ; the second stick last frame
PL      ds 1                    ; the town acting: 0 west, 1 east
ML      ds 1                    ; the lot it would mark
MK      ds 1                    ; and the kind
MF      ds 1                    ; 1: the mark is a rally
COST    ds 1

; The computer rival, when it plays the second town, keeps its own in what
; the second stick would use.
AS      = PB+1                  ; 1 and 2 it is choosing a target (rival.inc), 3 it has one,
                                ;   4 there is nothing it wants
AI      = PJ1                   ; the lot its choosing has reached
ATICK   = RPT+1                 ; frames until it next moves its hand

; Scratch with names. None of it lasts from one call of Work to the next.
IJ      = pbuf+13               ; a player's stick this frame, as the kit keeps it
IN      = pbuf+14               ;   pushed this frame and not last
IB      = pbuf+15               ;   bit 7: fire
ACC     = pbuf                  ; the month's money pass: four counts a town (month.inc).
                                ;   Nothing is drawn while it runs
DEF     = COST                  ; the border: a lot's defence
ATT     = PL                    ;   and the attack on it
