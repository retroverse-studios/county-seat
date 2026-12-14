; The board's variables.
Q_SIZE  = 6
pA      ds 2                    ; the tile being drawn
TMP     ds 1
SV      ds 1                    ; a lot's byte
CX      ds 1                    ; the cursor's lot, 0-11 and 0-7
CY      ds 1
SEEDN   ds 1                    ; lots of the sample laid out so far: 96 is all
DP      ds 1                    ; drawing the whole board: the next lot. 96: done
QN      ds 1                    ; lots waiting to be drawn again
Q       ds Q_SIZE
TD      ds 1                    ; text to draw: bits 0 and 1 the top line's halves, 2 and 3 the bottom's
BLINK   ds 1                    ; the cursor shows while bit 4 is 0
RPT     ds 1                    ; frames until a held stick moves again
SND     ds 1                    ; frames of sound left
PP      ds 1                    ; the lot being drawn
TB      ds 12                   ; half a line of text
