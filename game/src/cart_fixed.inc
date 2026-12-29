; This cartridge's routines for the fixed slice: the display routine, and
; the ones that must run while cartridge RAM, or another slice of ROM, is in
; the window where the game's own code is.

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
; lots, and 27 below. Entered in the blank line before the picture.
; A row of lots: the cursor's bar; five rows of picture, each a line of the
; western town's colour and a line of the eastern's; a white line (under a
; crossroads); a spare row, two lines; the cursor's bar again; a dark line.
        SUBROUTINE
ColKernel
        lda hudstop             ; bit 7: a screen of words, set by its work each frame, with the slice
        bpl .game               ; its picture is in: the title's (menu.inc) or the report card's.
        and #$0F                ; Both start where TitleKernel does. (There is no time here for more)
        sta $3F
        jmp TitleKernel
.game   lda #RAM_DL             ; the bars are in the first bank
        sta $3E
        lda colN                ; above the board: the time bar, white, and two dark lines.
        sta COLUPF              ; They are the first two bands of the bars (below)
        ldy #0
        jmp .band
.board  sta WSYNC               ; the second dark line: the jump here leaves no time to start the board
        ldy #0
ColOn   lda dlbank
        sta $3E
.row    DLINE 0, 7, colN        ; the cursor's bar
        ldx #5
.pair   DLINE 0, 0, colW        ; the picture: five rows of blocks
        DLINE 384, 0, colE
        iny
        dex
        bne .pair
        DLINE 0, 0, colN        ; white under a crossroads
        DLINE 0, 1, colW        ; the spare row
        DLINE 384, 1, colE
        DLINE 0, 2, colN        ; the cursor's bar again
        sta WSYNC               ; and a dark line
        lda #0
        sta PF0
        sta PF1
        sta PF2
        iny
        iny
        iny
        lda #SL_DRAW            ; (there is no room here for the rest: RowEnd, in draw.inc, comes back
        sta $3F                 ; to ColOn, or to ColEnd after the last row)
        jmp RowEnd
; Under the board, 28 lines of bars where the kit would draw its text.
; The playfield is in score mode: its left half takes the western town's
; colour and its right half the eastern's. A band is the same six bytes for
; a number of lines. The first HUD_TOP bands are the ones above the board.
ColEnd  lda hudW
        sta COLUP0
        lda hudE
        sta COLUP1
        lda #HUD_BANDS
        sta hudstop
        lda #RAM_DL
        sta $3E
        ldy #HUD_TOP
.band   ldx HudLines,y
.line   sta WSYNC
        lda HudMode,y           ; the towns' two colours, or for the pointer the
        sta CTRLPF              ; playfield's one, which is white
        lda HUD,y
        sta PF0
        lda HUD+16,y
        sta PF1
        lda HUD+32,y
        sta PF2                 ; ends at cycle 28
        lda HUD+48,y
        sta PF0                 ; 35
        lda HUD+64,y
        sta PF1                 ; 42
        nop
        lda HUD+80,y
        sta PF2                 ; 51
        dex
        bne .line
        iny
        cpy hudstop
        bne .band
        cpy #HUD_BANDS
        beq .done
        jmp .board              ; in the first dark line above the board
ColDone
.done   lda #HUD_TOP            ; for the next frame: the bars over the board end here
        sta hudstop
        lda #$10                ; as the kit left them. The last band is dark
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

; Rd0: A = byte X of the game's RAM. Wr0: A to byte X. Both keep X and
; lose Y; Rd0 leaves the flags as Y's, not A's.
        SUBROUTINE
Rd0     ldy #RAM_G
RdB     sty $3E                 ; RdB, WrB: byte X of RAM bank Y. They keep X, and WrB keeps A
        lda G0,x
GBack   ldy curslice
        sty $3F
        rts
Wr0     ldy #RAM_G
WrB     sty $3E
        sta G0W,x
        jmp GBack

; RvIn, RvOut: what the computer rival's scoring keeps from one call to
; the next (rival.inc), from the game's RAM to the variables and back.
        SUBROUTINE
RvIn    ldy #RAM_G
        sty $3E
        ldx #4
.a      lda G0+R_LEVEL,x
        sta PP,x
        dex
        bpl .a
        ldx #2
.b      lda G0+R_BEST,x
        sta ML,x
        dex
        bpl .b
        bmi GBack
RvOut   ldy #RAM_G
        sty $3E
        ldx #2
.c      lda ML,x
        sta G0W+R_BEST,x
        dex
        bpl .c
        lda MW
        sta G0W+R_DICE
        lda ME
        sta G0W+R_DICE+1
        jmp GBack

; WrH: A to byte X of the bars. Keeps X, loses Y.
WrH     ldy #RAM_DL
        sty $3E
        sta HUDW,x
        bne GBack

; RomRd: A = the byte at (rp),y in slice X. Keeps Y.
; RamRd: A = the byte at (rp),y in RAM bank X. RamWr: A to it; rp is on the
; half that is read, and comes back on the half that is written. Both keep Y.
RomRd   stx $3F
RRead   lda (rp),y
RBack   ldx curslice
        stx $3F
        rts
RamRd   stx $3E
        jmp RRead
RamWr   stx $3E
        tax
        lda rp+1
        ora #$04
        sta rp+1
        txa
        sta (rp),y
        jmp RBack

; Far: call the routine at (rp) in slice Y, and come back to the caller's.
; While it runs, the routines above put its slice back, not the caller's.
        SUBROUTINE
Far     lda curslice
        pha
        sty curslice
        sty $3F
        jsr .go
        pla
        sta curslice
        sta $3F
        rts
.go     jmp (rp)

; Ring: the eight lots round lot X to pbuf, and their second bytes to
; pbuf+8: up-left, up, up-right, left, right, down-left, down, down-right.
; Where the land ends the lot is 0, nobody's. Keeps X.
        SUBROUTINE
Ring    ldy #RAM_G
        sty $3E
        lda G0+G_LAND,x         ; bits 7 and 6: the lot is at the right edge, the left
        and #$C0
        cpx #10
        bcs .ntop
        ora #$20
.ntop   cpx #70
        bcc .nbot
        ora #$10
.nbot   sta pkeep               ; the sides with no lots beyond
        stx pcnt
        ldy #7
.n      lda #0
        sta pbuf,y
        lda #$20                ; (beyond the land's edge counts as water)
        sta pbuf+8,y
        lda RingEdge,y
        and pkeep
        bne .next
        lda pcnt
        clc
        adc RingStep,y
        tax
        lda G0+G_EXT,x
        sta pbuf+8,y
        lda G0,x
        sta pbuf,y
.next   dey
        bpl .n
        ldx pcnt
        jmp GBack
RingStep .byte 256-11, 256-10, 256-9, 256-1, 1, 9, 10, 11
RingEdge .byte $60, $20, $A0, $40, $80, $50, $10, $90

; The flood that finds which lots still join to a hall of their town
; (Game.trace_supply). A joined lot has bit 7 of its byte set. The lots
; still to spread from wait in a queue in the game's RAM.
FQ      = $F100
FQW     = $F500
FQ_HEAD = $FE
FQ_TAIL = $FF

; FloodSeed: every built hall is joined, and waits in the queue.
        SUBROUTINE
FloodSeed
        ldy #RAM_G
        sty $3E
        ldy #0
        ldx #NLOTS-1
.lot    lda G0,x
        and #$0F
        cmp #$0D                ; a hall, kind 3, of size 1 to 3
        bcc .next
        lda G0,x
        ora #$80
        sta G0W,x
        txa
        sta FQW,y
        iny
.next   dex
        bpl .lot
        sty FQW+FQ_TAIL
        lda #0
        sta FQW+FQ_HEAD
        jmp GBack

; FloodStep: spread from the next lot in the queue to the lots of the same
; town that touch it. Carry clear: the queue is empty, and the flood is done.
        SUBROUTINE
FloodStep
        ldy #RAM_G
        sty $3E
        ldy FQ+FQ_HEAD
        cpy FQ+FQ_TAIL
        beq .empty
        ldx FQ,y
        iny
        sty FQW+FQ_HEAD
        lda G0,x
        and #$30
        sta pkeep               ; the town spreading
        cpx #10
        bcc .right
        txa
        sbc #10
        jsr .try
.right  lda G0+G_LAND,x
        bmi .down               ; at the right edge
        txa
        clc
        adc #1
        jsr .try
.down   cpx #70
        bcs .left
        txa
        adc #10
        jsr .try
.left   lda G0+G_LAND,x
        asl
        bmi .next               ; at the left edge
        txa
        sec
        sbc #1
        jsr .try
.next   sec
        jmp GBack
.empty  clc
        jmp GBack
.try    stx prow
        tax
        lda G0,x
        bmi .not                ; joined already
        and #$30
        cmp pkeep
        bne .not
        lda G0,x
        ora #$80
        sta G0W,x
        ldy FQ+FQ_TAIL
        txa
        sta FQW,y
        iny
        sty FQW+FQ_TAIL
.not    ldx prow
        rts

; Dirty: the first lot from X on that must be drawn again: carry set, the
; lot in X, and its mark taken off. Carry clear: there is none.
        SUBROUTINE
Dirty   ldy #RAM_G
        sty $3E
.lot    lda G0+G_EXT,x
        bmi .hit
        inx
        cpx #NLOTS
        bcc .lot
        clc
        jmp GBack
.hit    and #$7F
        sta G0W+G_EXT,x
        sec
        jmp GBack
