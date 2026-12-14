; The board's variables.
Q_SIZE  = 6
TMP     ds 1
MODE    ds 1                    ; bit 7: letters. Clear: pictures
FR      ds 1                    ; counts frames
TMPX    ds 1
SV      ds 1                    ; a lot's byte
CX      ds 1                    ; the cursor's lot, 0-9 and 0-7
CY      ds 1
SEEDN   ds 1                    ; lots of the sample laid out so far: 80 is all
DP      ds 1                    ; drawing the whole board: the next lot. 80: done
QN      ds 1                    ; lots waiting to be drawn again
Q       ds Q_SIZE
TD      ds 1                    ; text to draw: bits 0 and 1 the top line's halves, 2 and 3 the bottom's
BLINK   ds 1                    ; the cursor shows while bit 4 is 0
RPT     ds 1                    ; frames until a held stick moves again
SND     ds 1                    ; frames of sound left
PP      ds 1                    ; the lot being drawn
PC      ds 1                    ; its column
FREV    ds 1                    ; bit 7: its blocks are stored right to left
FHIGH   ds 1                    ; bit 7: in the high four bits
GI      ds 1                    ; its tile, times 6
PG      ds 6                    ; its letter and size bar, placed
TB      ds 12                   ; half a line of text
