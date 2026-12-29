; The title's and the settings' lines of words, and what the stick does
; there. (The picture is menu.inc's.)
;
; The title's page:                      The settings' page:
;   4  1 PLAYER, or 2 PLAYERS              4  FOG OFF, or FOG ON
;   5  EASY, NORMAL or HARD: the rival     5  SOUND ON, or SOUND OFF
;   6  LEAN YEARS, or BOOM YEARS           6  STRIPED, or FILLED: the picture
;   7  the land: ten with names, RANDOM    7  BACK
;   8  SETTINGS
;
; Up and down choose a line, which is shown white; left and right change
; it; SELECT is the next line. Fire on SETTINGS or BACK turns the page, on a
; setting changes it, and anywhere else starts the game, as RESET does.
;
; BOOM YEARS: a town may be bigger before it pays for its size, so there is
; more money about. FOG: in a one-player game the rival's lots are plain
; squares, all but its halls.
        SUBROUTINE
MenuInput
        ldx #<TitleCol          ; the title's colours, for its lines to read
        ldy #>TitleCol
        lda #$96                ; and the lines not chosen: blue, or dim
        sta MDIM
        lda SWCHB
        and #$08
        bne .col
        ldx #<TitleBW
        ldy #>TitleBW
        lda #$06
        sta MDIM
.col    stx MCOL
        sty MCOL+1
        lda #$80|SL_TITLE       ; and the display routine is to draw them
        sta hudstop
        lda #$0E
        sta MHI
        jmp Music               ; the tune (sound.inc), which comes back here: the stack has no room for a call
MenuBack
        lda btnNew
        lsr
        bcc .land
        jmp Words               ; RESET: the game, on the land as it stands
.land   lda OPT                 ; the land chosen: one with a name, or the next of them all
        lsr                     ; each frame, so that RANDOM is whichever fire lands on
        lsr
        and #$0F
        cmp #LANDS_NAMED
        bcs .any
        tax
        lda NamedLand,x
        sta LANDN
        bne .fire
.any    inc LANDN
        bne .fire
        inc LANDN
.fire   lda btnNew
        bpl .nofire
        ldx MROW
        lda MPAGE
        bne .f2
        cpx #8
        beq .turn
        lda #ROOM_PLAY          ; fire: the game
        sta nextroom
        jmp Words
.f2     cpx #7
        beq .turn
        lda #$80                ; on a setting: as the stick to the right
        sta TMP
        jmp .change
.turn   lda MPAGE               ; SETTINGS and BACK: the other page
        eor #1
        sta MPAGE
        beq .back
        lda #4
        bne .tr
.back   lda #8
.tr     sta MROW
        jmp Words
.nofire and #$02
        beq .stick
        lda #$20                ; SELECT: down a line
        bne .ud
.stick  lda joyNew
        and #$30
        beq .lr
.ud     sta TMP
        ldx MROW
        ldy MPAGE
.step   lda TMP
        and #$20
        beq .up
        inx
        txa
        cmp RowsEnd,y
        bcc .set
        ldx #4
        bne .set
.up     dex
        cpx #4
        bcs .set
        ldx RowsEnd,y
        dex
.set    cpx #5                  ; two players: no rival to set
        bne .ok
        tya
        bne .ok
        bit OPT
        bmi .step
.ok     stx MROW
        jmp Words
.lr     lda joyNew
        and #$C0
        bne .have
        jmp Words
.have   sta TMP                 ; bit 7: right
.change ldx MROW
        lda MPAGE
        beq .p1
        cpx #7                  ; the settings: each a bit
        bcs .done
        lda SETS
        eor SetBit-4,x
        sta SETS
.done   jmp Words
.p1     cpx #4
        bne .n4
        lda OPT
        eor #$80
        sta OPT
        jmp Words
.n4     cpx #5
        bne .n5
        bit TMP
        bmi .more
        lda OPT
        and #$03
        beq .done
        dec OPT
        jmp Words
.more   lda OPT
        and #$03
        cmp #2
        bcs .done
        inc OPT
        jmp Words
.n5     cpx #6
        bne .n6
        lda OPT
        eor #$40
        sta OPT
        jmp Words
.n6     cpx #7
        bne .done
        lda OPT                 ; the land: 0 to 9 the ones with names, 10 any
        lsr
        lsr
        and #$0F
        tay
        bit TMP
        bmi .next
        dey
        bpl .put
        ldy #LANDS_NAMED
        bne .put
.next   iny
        cpy #LANDS_NAMED+1
        bcc .put
        ldy #0
.put    tya
        asl
        asl
        sta TMP
        lda OPT
        and #$C3
        ora TMP
        sta OPT
; Words: where each line's words are, for the display routine.
Words   lda MPAGE
        bne .page2
        ldx #0
        bit OPT
        bpl .p
        inx
.p      lda Times5,x
        sta MTEXT
        ldx #LINE_NONE
        bit OPT
        bmi .lv
        lda OPT
        and #$03
        clc
        adc #2
        tax
.lv     lda Times5,x
        sta MTEXT+1
        ldx #5
        bit OPT
        bvc .ga
        inx
.ga     lda Times5,x
        sta MTEXT+2
        lda OPT
        lsr
        lsr
        and #$0F
        clc
        adc #LINE_LAND
        tax
        lda Times5,x
        sta MTEXT+3
        lda #LINE_SETTINGS*5
        sta MTEXT+4
        rts
.page2  ldx #LINE_SETTINGS+1
        bit SETS
        bpl .s1
        inx
.s1     lda Times5,x
        sta MTEXT
        ldx #LINE_SETTINGS+3
        lda SETS
        and #$20
        beq .s2
        inx
.s2     lda Times5,x
        sta MTEXT+1
        ldx #LINE_SETTINGS+5
        bit SETS
        bvc .s3
        inx
.s3     lda Times5,x
        sta MTEXT+2
        lda #[LINE_SETTINGS+7]*5
        sta MTEXT+3
        lda #LINE_NONE*5
        sta MTEXT+4
        rts
RowsEnd .byte 9, 8              ; one past each page's last line
SetBit  .byte $80, $20, $40     ; fog, sound off, a filled picture
Times5
I       SET 0
        REPEAT LINE_NONE+1
        .byte I*5
I       SET I+1
        REPEND
