; Conceding, in slice SL_OPTS. Hold fire and pull the stick down for a
; second: the game stops, and a screen asks CONCEDE? The stick down again is
; yes, and fire is no. Nothing is answered until the player who asked has let
; go of both, so the hold that asks cannot answer too; and if both are pushed
; at once it is no. With two players only the one who asked can answer, and
; the answers are in that town's colour.
;
; The screen is the title's, with other words (menu.inc). It takes the first
; town's cursor and the place its waiting mark goes, so it comes only when no
; mark waits, no sums are being done and no lot waits to be drawn, and the
; cursor is put by.
;
; Yes ends the month at once. When its sums are done the other town has won
; (month.inc's End), so a conceded game is a whole number of months, as any
; other is.
GS_ASK  = 8                     ; GS while it asks
CONCEDE_HOLD = 60               ; frames
        SUBROUTINE
Concede lda GS                  ; every frame of a game, before the sticks are read
        cmp #GS_ASK
        beq .asked
        cmp #2
        bne .no
        ldx #S_GAVE
        jsr SRd
        cmp #0
        beq .play
        lda #$FF                ; it is conceded, and the month's sums are to come: the cursors stay
        sta RPT
        sta RPT+1
.no     jmp SoundOn
.play   tax
        jsr ConStick
        bcc .second
        cmp #$20
        beq .held
.second bit OPT
        bpl .free
        ldx #1
        jsr ConStick
        bcc .free
        cmp #$20
        beq .held
.free   lda #0
        beq .count
.held   stx TMPX
        ldx #S_HOLD
        jsr SRd
        cmp #CONCEDE_HOLD
        bcs .ask
        adc #1
.count  ldx #S_HOLD
        jsr SWr
        jmp SoundOn
.ask    lda MS
        ora QN
        bne .out
        lda PEND
        and PEND+1
        bpl .out
        ldx TMPX
        lda #$C0                ; when this fire is let go it marks nothing
        sta PB,x
        txa
        ldx #S_HOLD             ; from now on: who asked, and bit 7 once both are let go
        jsr SWr
        lda CUR
        ldx #S_CUR
        jsr SWr
        lda #4                  ; the question is the line lit
        sta MROW
        lda #GS_ASK
        sta GS
        lda #0
        sta SND
.asked  ldx #S_HOLD
        jsr SRd
        sta TMPX
        and #1
        tax
        jsr ConStick
        bcs .fire
        and #$20
        bne .down
        lda TMPX                ; neither: it can be answered
        ora #$80
        ldx #S_HOLD
        jsr SWr
.show   lda TMPX                ; the words, and their colours
        and #1
        tax
        ldy #<TitleCol
        lda SWCHB
        and #$08
        bne .col
        inx
        inx
        ldy #<TitleBW
.col    sty MCOL
        ldy #>TitleCol
        cpx #2
        bcc .page
        ldy #>TitleBW
.page   sty MCOL+1
        lda ConHue,x
        sta MDIM
        lda #$0E
        sta MHI
        lda #$80|SL_TITLE
        sta hudstop
        ldx #4
.word   lda ConWords,x
        sta MTEXT,x
        dex
        bpl .word
.out    jmp SoundOn
.fire   lda #0
        beq .answer
.down   lda #1
.answer bit TMPX
        bpl .show
        sta TMP                 ; 1 yes, 0 no. The game's own back in its place:
        ldx #S_CUR
        jsr SRd
        sta CUR
        ldx #S_HOLD
        lda #0
        jsr SWr
        lda #$FF
        sta PEND
        lda #HUD_TOP
        sta hudstop
        lda #2
        sta GS
        lda TMPX
        and #1
        tax                     ; who asked
        lda TMP
        bne .yes
        lda #$C0                ; no: the game goes on, and this fire marks nothing
        sta PB,x
        jmp SoundOn
.yes    inx
        txa
        ldx #S_GAVE
        jsr SWr
        lda #MONTH_FRAMES-1     ; the month ends now,
        sta TICK
        lda #0                  ; and the stick that said so moves no cursor
        sta joyNew
        lda #$FF
        sta RPT
        sta RPT+1
        jmp SoundOn

; ConStick: A = town X's stick, as the kit keeps the first: bit 7 right, 6
; left, 5 down, 4 up. Carry set: fire is held.
ConStick
        txa
        bne .east
        lda btn
        asl
        lda joy
        rts
.east   lda SWCHA
        eor #$FF
        asl
        asl
        asl
        asl
        sta TMP
        lda INPT5
        eor #$FF
        asl
        lda TMP
        rts
ConHue  .byte COL_WEST, COL_EAST, BW_WEST, BW_EAST
ConWords .byte LINE_ASK*5, LINE_NONE*5, [LINE_ASK+1]*5, [LINE_ASK+2]*5, LINE_NONE*5
