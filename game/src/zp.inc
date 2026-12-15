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

GS      ds 1                    ; 0 the land is being read, 1 the towns founded, 2 play
LANDN   ds 1                    ; which land, 1 to 255
LSL     ds 1                    ; the slice it is in
LN      ds 1                    ; reading it: the next of its 20 bytes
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
TBAR    ds 1                    ; blocks of time left, each way from the middle: 20 to 0

BLINK   ds 1                    ; the cursor shows while bit 4 is 0
RPT     ds 1                    ; frames until a held stick moves again
SND     ds 1                    ; frames of sound left
PB      ds 1                    ; the buttons as they were last frame
FH      ds 1                    ; bit 7: this press of fire has chosen a tool, so it marks nothing
PL      ds 1                    ; the town acting: 0 west, 1 east
ML      ds 1                    ; the lot it would mark
MK      ds 1                    ; and the kind
MF      ds 1                    ; 1: the mark is a rally
COST    ds 1
