; This cartridge's routines for the fixed slice: the board's display
; routine, and the ones that must run while cartridge RAM is in the window.

; DLINE town, row, colour: one TV line of playfield, read from cartridge
; RAM. town is 0 for the western town's lines and 384 for the eastern's.
; Y is the row of lots times 8, plus a row; row is added to it.
; The playfield is 40 blocks: PF0, PF1 and PF2 for the left 20, then the
; same three again for the right 20, each stored after the beam has passed
; its left showing and before its right. The stores end at cycles 13, 20
; and 27, then 34, 41 and 52.
        MAC DLINE
        sta WSYNC
        lda {3}
        sta COLUPF
        lda DL+{1}+{2},y
        sta PF0
        lda DL+{1}+64+{2},y
        sta PF1
        lda DL+{1}+128+{2},y
        sta PF2
        lda DL+{1}+192+{2},y
        sta PF0
        lda DL+{1}+256+{2},y
        sta PF1
        nop
        nop
        lda DL+{1}+320+{2},y
        sta PF2
        ENDM

; ColKernel: 4 lines above the board, the board's 128 lines, 16 a row of
; lots, and 27 below. tools/colour.py,
; LINES, is the same list. Entered in the blank line before the picture.
        SUBROUTINE
ColKernel
        lda colN                ; above the board: the time bar, white, and two dark lines.
        sta COLUPF              ; They are the first two bands of the bars (below)
        lda #HUD_TOP
        sta hudstop
        ldy #0
        jmp .band
.board  sta WSYNC               ; the second dark line: the jump here leaves no time to start the board
        lda dlbank
        sta $3E
        ldy #0
.row    DLINE 0, 7, colN        ; the cursor's bar
        DLINE 0, 0, colW        ; the letter: five rows of blocks
        DLINE 384, 0, colE
        DLINE 0, 1, colW
        DLINE 384, 1, colE
        DLINE 0, 2, colW
        DLINE 384, 2, colE
        DLINE 0, 3, colW
        DLINE 384, 3, colE
        DLINE 0, 4, colW
        DLINE 384, 4, colE
        DLINE 0, 5, colN        ; white under a crossroads
        DLINE 0, 6, colW        ; the size
        DLINE 384, 6, colE
        DLINE 0, 7, colN        ; the cursor's bar again
        sta WSYNC               ; and a dark line
        lda #0
        sta PF0
        sta PF1
        sta PF2
        tya
        clc
        adc #8
        tay
        cpy #64
        beq .end
        jmp .row
; Under the board, 28 lines of bars where the kit would draw its text.
; The playfield is in score mode: its left half takes the western town's
; colour and its right half the eastern's. A band is the same six bytes for
; a number of lines. tools/colour.py makes them (hud.inc). The first
; HUD_TOP bands are the ones above the board.
.end    lda hudW
        sta COLUP0
        lda hudE
        sta COLUP1
        lda #$12
        sta CTRLPF
        lda #HUD_BANDS
        sta hudstop
        ldy #HUD_TOP
.band   ldx HudLines,y
.line   sta WSYNC
        lda HudA,y
        sta PF0
        lda HudB,y
        sta PF1
        lda HudC,y
        sta PF2
        nop
        lda HudD,y
        sta PF0                 ; ends at cycle 30
        nop
        nop
        lda HudE,y
        sta PF1                 ; 41
        nop
        nop
        lda HudF,y
        sta PF2                 ; 52
        dex
        bne .line
        iny
        cpy hudstop
        bne .band
        cpy #HUD_BANDS
        beq .done
        jmp .board              ; in the first dark line above the board
.done   lda #$10                ; as the kit left them. The last band is dark
        sta CTRLPF
        lda #CURSOR_COL
        sta COLUPF
        lda #CELL_COL
        sta COLUP0
        sta COLUP1
        jmp HiEnd               ; in the 159th line: the kit ends it and draws one more, dark

        include "hud.inc"

; PutLot: the lot in pbuf to the lines. preg, prow and pkeep say where.
        SUBROUTINE
PutLot  lda pbank
        sta $3E
        ldx preg
        lda #0
        jsr .set
        lda preg
        clc
        adc #6
        tax
        lda #8
        jsr .set
        lda curslice
        sta $3F
        rts
.set    sta pcnt                ; where in pbuf
        lda RegLo,x
        sta rp
        sta wp
        lda RegHi,x
        ora #>DL
        sta rp+1
        ora #>(DLW-DL)
        sta wp+1
        lda prow
        clc
        adc #7
        tay
        lda pcnt
        adc #7
        tax
        lda #8
        sta pcnt
.k      lda (rp),y              ; never crosses a page: each byte's 64 rows start at a multiple of 64
        and pkeep
        ora pbuf,x
        sta (wp),y
        dey
        dex
        dec pcnt
        bne .k
        rts

; Where each town's six playfield bytes start in the bank: 64 apart.
RegLo   .byte $00,$40,$80,$C0,$00,$40,$80,$C0,$00,$40,$80,$C0
RegHi   .byte 0,0,0,0,1,1,1,1,2,2,2,2

; BoardRd: A = lot X of the board. BoardWr: A to lot X. Both keep X.
        SUBROUTINE
BoardRd ldy #RAM_DL
        sty $3E
        lda BRD,x
        ldy curslice
        sty $3F
        rts

BoardWr ldy #RAM_DL
        sty $3E
        sta BRDW,x
        ldy curslice
        sty $3F
        rts
