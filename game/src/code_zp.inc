; The variables of the screen that shows the report's QR code (code.inc), and
; of what makes it (pack.inc, message.inc). It is a room of its own that the
; card goes to and comes back from, so what the card and the game shown again
; need must keep: GS, TICK, RPT, PB, SHOW, CWHO, COST, MS, MI, DP, HUDN, QN,
; TOOL, MONEY, HALLS, PEOPLE, MONTH, TBAR, OPT, SETS, LANDN and the second
; cursor. The words of the card are done with, and so are its colours, which
; are worked out again every frame.
QST     = Q                     ; what is being done: QS_WORDS on
QI      = Q+1                   ; how far it has got
QK      = Q+2                   ; the byte of the code, or the block of the message. Leaving: 2 for the title
QB      = Q+3                   ; its bits, as they go
QROW    = Q+4                   ; the walk: the row of squares, from the bottom,
QS      = Q+5                   ; 0 the right of its two columns, 1 the left,
QDIR    = DICE                  ; 0 up, 1 down,
QC      = DICE+1                ; and which the right one is
QCNT    = BLINK
QT      = TMP                   ; short-lived
QT2     = TMPX
QF0     = t0                    ; 2 bytes: where the right column's fixed squares are listed,
QF1     = t0+2                  ; and the left one's,
QM0     = t0+4                  ; and the dot of each in its strip
QM1     = t0+5
QLINE   = t0+6                  ; the display routine's
QHOLD   = t0+7
QEC     = pbuf                  ; the 20 bytes that correct a block, while they are worked out, and one more
        IF [QEC + 21 > dlbank] || [Q_SIZE < 6] || [t0 + 8 > pDH + 2]
            ECHO "the code's variables run past the places found for them"
            ERR
        ENDIF
PKJ     = SV                    ; the next letter of the report
PKLEN   = LD                    ; and how many there are, with the game's own and the check
PKACC   = PP                    ; the message: bits on their way to a byte
PKNB    = FREV                  ;   how many it still wants
PKLO    = FHIGH                 ;   the bits being put, from the top of PKHI on
PKHI    = MW
PKPH    = ME                    ;   and which part comes next

; pack.inc's own, over QEC's: it is done with them before that begins
PST     = QEC                   ; what is being done
PTRY    = QEC+1                 ; how much is being left out: 0 to 5,
PLEFT   = QEC+2                 ;   and its bits
PN      = QEC+3                 ; letters written
PACC    = QEC+4                 ; bits on their way to a letter,
PNB     = QEC+5                 ;   and how many it still wants
PCHK    = QEC+6                 ; the check
PV      = QEC+7                 ; the bits being put, from the top
PY      = QEC+8
PI      = QEC+9                 ; the lot, or the sample
PJ      = QEC+10                ; the sample before, or the lots passed over
PT      = QEC+11
PSN     = QEC+12                ; the last sample
PTN     = QEC+13                ; the sample of the board at the turn
PBK     = QEC+14                ; the board being read: its RAM bank,
POF     = QEC+15                ;   and where in it
PLK     = QEC+16
PROAD   = QEC+17                ; 3 bytes: the lots of the crossroads
PF      = QEC+20                ; the board being written: bit 7 its kinds too, bit 6 its sizes
; and what the walk has not begun with
PLAND   = QB
PLOT    = QROW
PLFT    = QS
PUP     = QDIR
PO      = QC                    ; an owner
PBK2    = QF0                   ; the board ten months before the turn. 0: the land as the game began,
POF2    = QF0+1
PHOME   = QF1                   ;   2 bytes: and each town's hall then

; In the RAM bank of what is kept through a game (sound.inc)
SP_HOLD = $F180                 ; who holds each crossroads every fifth month, two bits each,
SP_HALL = $F1A0                 ;   and the halls: the first town's, and four times the second's
SP_HEAD = $F1C0                 ; the report's first numbers
SP_LET  = $F200                 ; its letters, after the game's own: 0 to 31 each
MSG_PAGE = $F3                  ; the code's message, 156 bytes, and its correction, 40

QS_WORDS = 0                    ; the two lines of text
QS_COPY = 1                     ; the display routine and the empty code to the RAM (code.inc)
QS_PACK = 2                     ; the report (pack.inc)
QS_TEXT = 3                     ; the message (message.inc),
QS_FIX  = 4                     ;   and its correction
QS_WALK = 5                     ; the message's squares, a few at a time (code.inc)
QS_DONE = 6
QS_LEAVE = 7
