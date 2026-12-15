; The title and the options, on a screen of their own (TitleKernel, below):
; the name in big blocks with a colour to each line, and under it four
; lines of small letters. What they say and what the stick does is in
; opts.inc, in a slice of its own: this one is full of letters. While the
; title shows, the game's variables are free:
MROW    = CUR           ; the line chosen: 4 to 8
MTEXT   = Q             ; and Q+1 to Q+4: where each line's words are in the tables
MDIM    = Q+5           ; the colour of the lines not chosen
MPAGE   = TICK          ; 0 the title's page, 1 the settings'
MHI     = PEND          ; the colour of the line chosen
MCOL    = hudW          ; and hudE: where the title's colours are
krow    = TMP           ; the display routine's: the row of dots,
ktmp    = TMPX
kcnt    = SV            ;   rows left in a line of words,
kslot   = LD            ;   and the line of words
MENU_GAP = 8            ; dark lines between the title and the options
MENU_PAD = 160-3-TITLE_LINES-MENU_GAP-5*14-1    ; and under them, to the 159 lines the board's routine draws

; The small letters are the two players, each shown three times, 8 dots
; apart, so the six make 48 dots. Each player's byte is changed while the
; beam is between its copies. With VDELP set, a byte stored for one player
; shows when the other's is stored, which is what lets four stores, three
; cycles apart, change six copies in time. The stores end at cycles 45, 48,
; 51 and 54, and no read crosses a page. (As Stake & Claim's title does it.)
        MAC TLINE               ; {1}: the tables' name
        ldy krow                ; 3
        lda {1}0,y              ; 7
        sta GRP0                ; 10
        lda {1}1,y              ; 14
        sta GRP1                ; 17
        lda {1}2,y              ; 21
        sta GRP0                ; 24
        lda {1}5,y              ; 28
        sta ktmp                ; 31
        ldx {1}4,y              ; 35
        lda {1}3,y              ; 39
        ldy ktmp                ; 42
        sta GRP1                ; 45
        stx GRP0                ; 48
        sty GRP1                ; 51
        sta GRP0                ; 54
        ENDM

; TitleKernel: the whole picture, in place of the board's. Entered from
; ColKernel with this slice in the window; it reads ROM only. Three dark
; lines while the two players are put in place, the title's lines, and four
; lines of words of 14 lines each: five of them.
        MAC TSCREEN             ; {1}: the big words' tables; {2}: the small letters'
        lda #TEXT_X
        ldx #0
        jsr PosObject
        lda #TEXT_X+8
        ldx #1
        jsr PosObject
        sta WSYNC
        sta HMOVE
        lda #3                  ; three copies, close; and each player's byte waits for the other's
        sta NUSIZ0
        sta NUSIZ1
        sta VDELP0
        sta VDELP1
        lda #$10
        sta CTRLPF
        ldy #0
.line   sta WSYNC
        lda (MCOL),y
        sta COLUPF
        lda {1}0,y
        sta PF0
        lda {1}1,y
        sta PF1
        lda {1}2,y
        sta PF2                 ; ends at cycle 29
        lda {1}3,y
        sta PF0                 ; 36
        lda {1}4,y
        sta PF1                 ; 43
        nop
        lda {1}5,y
        sta PF2                 ; 52
        iny
        cpy #TITLE_LINES
        bne .line
        ldx #MENU_GAP
.gap    sta WSYNC
        lda #0
        sta PF0
        sta PF1
        sta PF2
        dex
        bne .gap
        stx kslot
.slot   sta WSYNC               ; four dark lines before each line of words
        lda #0
        sta GRP0
        sta GRP1
        sta GRP0
        ldx kslot
        cpx #5
        beq .end
        inc kslot
        lda MTEXT,x
        sta krow
        txa
        clc
        adc #4
        cmp MROW
        beq .white
        lda MDIM
        bne .colour
.white  lda MHI
.colour sta COLUP0
        sta COLUP1
        lda #5
        sta kcnt
        sta WSYNC
        sta WSYNC
        sta WSYNC
.row    sta WSYNC               ; a row of dots is two lines
        TLINE {2}
        sta WSYNC
        TLINE {2}
        inc krow                ; 59
        dec kcnt                ; 64
        bne .row                ; 67
        jmp .slot               ; 70
      IF >.row != >*
        ECHO "the options' letters' loop crosses a page"
        ERR
      ENDIF
.end    sta VDELP0              ; A is 0
        sta VDELP1
        ldx #MENU_PAD
.pad    sta WSYNC
        dex
        bne .pad
        jmp ColDone
        ENDM

        SUBROUTINE
TitleKernel
        TSCREEN Title, Txt

