; After a game. Fire, once the words that say who won are up, counts the
; board (a few lots a frame), works out the report card's five lines and the
; turn's, and shows a menu: REPORT CARD, THE TURN, REPLAY, QR CODE and NEW
; GAME. Up and down choose, and fire takes it; fire, or the stick to the
; left, comes back to the menu, and from the menu left is the board again.
; tools/gen.py's card() and turn() are the same sums in Python.
;
; The report card, on a screen of its own (CardKernel):
;   why it was won: the other town conceded; or the last hall taken; or the crossroads (their people
;     were the whole margin); or the land (6 more lots taken than lost);
;     or, if none of those, houses
;   HOMES  the town's people
;   TRADE  shops with three houses each to buy from them, 4 at most
;   FIGHT  lots taken from the rival, against lots lost to it
;   ROADS  crossroads built on
; It is the player's in a one-player game, and the winner's with two.
;
; The turn: when the lead in people last changed hands and who took it or,
; if it never did, when the town that led pulled away most in five months.
;
; The replay: up to five of the boards kept every fifth month (sound.inc's
; Recorder), round the turn, one for each press of fire, with the time bar
; and the lead as they were. Then the last board, and the words.
;
; The QR code is a screen of its own (code.inc). It needs the month of the
; turn, which is why that is worked out before the menu comes.
;
; What all this counts is kept in variables the game has finished with:
CH      = RPT                   ; each town's built houses
CS      = PB                    ;   its built shops, not cut off
CR      = ML                    ;   and its crossroads (ML, MK)
CSCAN   = COST                  ; 0, or the lot the count has reached, and one
CWHO    = PEND+1                ; whose card it is
CGS     = TICK                  ; while the card shows: how the game ended (GS)
CFROM   = RPT                   ; once the card is worked out: the first board to show again, 0 none,
CTO     = RPT+1                 ;   and the last
CPAGE   = PB                    ;   what is on show: 0 the menu, 1 the report card, 2 the turn,
                                ;   3 the QR code has been. 9: the turn is still to be worked out
CALL    = PB+1                  ;   1: every lot of the board is to be drawn
SHOW    = PJ1                   ; the board being shown again, 0 none
        SUBROUTINE
ARd     ldy #RAM_S
        jmp RdB
AWr     ldy #RAM_S
        jmp WrB
Over    lda GS
        cmp #7
        bcc .board
        beq .card
        rts                     ; (a player is asked whether to concede: concede.inc)
.card   jmp CardInput
.board  lda SHOW
        beq .plain
        jmp ShowStep
.plain  lda CSCAN
        bne .scan
        lda btnNew
        bpl .out
        lda QN                  ; (the board is still being drawn: its list is where the lines go)
        bne .out
        ldx #S_SNAP             ; (or being kept)
        jsr ARd
        cmp #NLOTS
        bcc .out
        ldx #S_ROOM             ; (whether there is RAM to keep the last board in)
        jsr ARd
        sta CWHO
        lda #0
        sta CH
        sta CH+1
        sta CS
        sta CS+1
        sta CR
        sta CR+1
        lda #1
        sta CSCAN
.out    rts
.scan   TIME_LEFT 12
        bcc .out
        ldx CSCAN
        dex
        jsr Rd0
        sta SV
        lda CWHO                ; the board as it ended is kept too, to come back to
        cmp #1
        bne .lone
        txa
        clc
        adc #80*[SNAP_LAST - SNAP_LAST/3*3]
        tax
        lda SV
        ldy #SNAP_BANK+SNAP_LAST/3
        jsr WrB
.lone   lda SV
        and #$03
        beq .next               ; nothing built
        lda SV
        and #$30
        beq .next
        lsr
        lsr
        lsr
        lsr
        tax
        dex                     ; the town
        lda SV
        and #$0C
        bne .shop
        inc CH,x
        bne .road
.shop   cmp #$04
        bne .road
        bit SV
        bvs .road               ; cut off
        inc CS,x
.road   stx TMPX
        lda CSCAN
        clc
        adc #159
        tax
        jsr Rd0
        and #$03
        cmp #$03
        bne .next
        ldx TMPX
        inc CR,x
.next   inc CSCAN
        lda CSCAN
        cmp #NLOTS+1
        bcc .scan
; The lines.
        ldx #S_TAKEN
        jsr ARd
        sta pbuf
        inx
        jsr ARd
        sta pbuf+1
        lda GS
        sta CGS
        sec
        sbc #3
        sta TMP                 ; who won: 0, 1, or 2 nobody
        ldx #0
        bit OPT
        bpl .who
        cmp #2
        bcs .who
        tax
.who    stx CWHO
        ldy #0                  ; why
        cmp #2
        bcs .why
        ldx #S_GAVE
        jsr ARd
        cmp #0
        beq .fair
        ldy #5
        bne .why
.fair   lda TMP
        tax
        eor #1
        tay
        lda HALLS,y
        beq .hall
        lda CR,x
        sec
        sbc CR,y
        beq .land
        bcc .land
        asl
        asl
        sta TMPX                ; the people the roads were worth
        lda PEOPLE,x
        sec
        sbc PEOPLE,y
        cmp TMPX
        beq .roads
        bcc .roads
.land   lda pbuf,y
        clc
        adc #CARD_FIGHT
        sta TMPX
        lda pbuf,x
        cmp TMPX
        ldy #3
        bcs .why
        iny
        bne .why
.hall   ldy #1
        bne .why
.roads  ldy #2
.why    lda CTimes5,y
        sta MTEXT
        ldx CWHO                ; HOMES
        ldy #CARD_REASONS
        lda PEOPLE,x
        cmp #CARD_H0
        bcs .homes
        iny
        cmp #CARD_H1
        bcs .homes
        iny
        cmp #CARD_H2
        bcs .homes
        iny
.homes  lda CTimes5,y
        sta MTEXT+1
        lda CH,x                ; TRADE: a shop for every three houses,
        ldy #0
.three  cmp #3
        bcc .most
        sbc #3
        iny
        bne .three
.most   cpy #4                  ; four at most,
        bcc .has
        ldy #4
.has    tya
        cmp CS,x                ; and no more than there are
        bcc .pay
        lda CS,x
.pay    sta TMPX
        lda #4
        sec
        sbc TMPX
        cmp #4
        bcc .trade
        lda #3
.trade  clc
        adc #CARD_REASONS+4
        tay
        lda CTimes5,y
        sta MTEXT+2
        txa                     ; FIGHT
        eor #1
        tay
        lda pbuf,y
        clc
        adc #CARD_FIGHT
        sta TMPX
        lda pbuf,x
        cmp TMPX
        bcs .f0
        cmp pbuf,y
        bcs .f1
        adc #5                  ; (carry is clear)
        cmp pbuf,y
        bcs .f2
        lda #3
        bne .fight
.f0     lda #0
        beq .fight
.f1     lda #1
        bne .fight
.f2     lda #2
.fight  clc
        adc #CARD_REASONS+8
        tay
        lda CTimes5,y
        sta MTEXT+3
        lda #3                  ; ROADS
        sec
        sbc CR,x
        clc
        adc #CARD_REASONS+12
        tay
        lda CTimes5,y
        sta MTEXT+4
        ldx #S_CUR              ; (the line lit is kept where the first town's cursor is)
        lda CUR
        jsr AWr
        lda #0
        sta CSCAN
        lda #9
        sta CPAGE
        lda #7
        sta GS
        lda #S_CARD
KeepLines                       ; the five lines and whose they are, to RAM_S from A on
        clc
        adc #5
        tax
        lda CWHO
        jsr AWr
        ldy #4
.k      dex
        sty TMP
        lda MTEXT,y
        jsr AWr
        ldy TMP
        dey
        bpl .k
        rts

; CardInput: every frame the menu, the card or the turn shows.
        SUBROUTINE
CardInput
        lda CPAGE
        cmp #9
        bne .on
        jmp TurnLines           ; the frame after the card's. The menu is the next
.menu   sta MROW                ; the menu, with this line lit
        lda #0
        sta CPAGE
        jmp .words
.on     cmp #3
        bcc .page
        lda #7                  ; back from the QR code
        bne .menu
.page   tax
        beq .choose
        lda btnNew              ; the card or the turn: fire or left, the menu
        bmi .back
        bit joyNew
        bvc .words
.back   txa
        clc
        adc #3
        bne .menu
.choose bit joyNew
        bvs .board
        lda btnNew
        bmi .fire
        lda joyNew
        and #$30
        beq .words
        and #$20
        beq .up
        inc MROW
        lda MROW
        cmp #9
        bcc .words
        lda #4
        bne .row
.up     dec MROW
        lda MROW
        cmp #4
        bcs .words
        lda #8
.row    sta MROW
.words  jmp MenuWords
.fire   lda MROW
        cmp #6
        bcc .show
        beq .again
        cmp #7
        beq .code
        lda #6                  ; NEW GAME: the title, as MenuEnter has it
        sta GS
        lda #0
        sta MSTEP
        sta MPAGE
        lda #4
        sta MROW
        rts
.show   sbc #2                  ; (carry is clear) the card, 1, or the turn, 2
        sta CPAGE
        lda #4                  ; its first line is the one lit
        sta MROW
        bne .words
.code   lda #3                  ; the report's QR code (code.inc), which comes back here
        sta CPAGE
        lda #0
        sta QST
        sta QI
        lda #ROOM_CODE
        sta room
        rts
.board  jmp .plain              ; the board as it ended, and the words
.again  jsr .plain
        lda CFROM
        beq .stay               ; as it ended, if no other was kept
        lda #4                  ; or as it was: the bars are put by
        sta TMP
.keep   ldx TMP
        ldy SaveAt,x
        lda $00,y
        pha
        txa
        clc
        adc #S_SAVE
        tax
        pla
        jsr AWr
        dec TMP
        bpl .keep
        lda #BANNER_STEPS       ; no words over it
        sta MI
        lda #1
        sta CALL
        lda CFROM
        jmp ShowLoad
.plain  lda #HUD_TOP
        sta hudstop
        lda CGS
        sta GS
        ldx #S_CUR
        jsr ARd
        sta CUR
.stay   rts

; MenuWords: the lines of what is on show, and their colours.
        SUBROUTINE
MenuWords
        lda #0
        sta SV                  ; 3 for a black and white set
        lda SWCHB
        and #$08
        bne .tv
        lda #3
        sta SV
.tv     ldx CPAGE
        bne .kept
        lda #$80|SL_TITLE       ; the menu: on the title's screen, in the title's colours
        sta hudstop
        ldy #4
.line   lda OverWords,y
        sta MTEXT,y
        dey
        bpl .line
        lda #$0E
        sta MHI
        ldx #<TitleCol
        ldy #>TitleCol
        lda SV
        beq .blue
        ldx #<TitleBW
        ldy #>TitleBW
        lda #$06
        bne .dim
.blue   lda #$96
.dim    sta MDIM
        bne .col
.kept   lda #$80|SL_CARD
        sta hudstop
        ldy #S_CARD             ; the card's five lines, or the turn's, and whose they are
        dex
        beq .from
        ldy #S_TURN
.from   sty TMPX
        lda #5
        sta TMP
.read   lda TMPX
        clc
        adc TMP
        tax
        jsr ARd
        ldx TMP
        cpx #5
        beq .who
        sta MTEXT,x
        jmp .next
.who    sta CWHO
.next   dec TMP
        bpl .read
        lda CGS                 ; the first line in the winner's colour, or white on the turn's page,
        sec
        sbc #3
        ldx CPAGE
        dex
        beq .won
        lda #2
.won    clc
        adc SV
        tax
        lda CardHue,x
        sta MHI
        lda CWHO                ; the marks in the colour of the town they are for
        clc
        adc SV
        tax
        lda CardHue,x
        sta MDIM
        ldx #<CardCol
        ldy #>CardCol
        lda SV
        beq .col
        ldx #<CardBW
        ldy #>CardBW
.col    stx MCOL
        sty MCOL+1
        rts
OverWords .byte LINE_OVER*5, [LINE_OVER+1]*5, [LINE_OVER+2]*5, [LINE_OVER+3]*5, [LINE_OVER+4]*5
CardHue .byte COL_WEST, COL_EAST, $0E, BW_WEST, BW_EAST, $0E
SaveAt  .byte PEOPLE, PEOPLE+1, MONEY, MONEY+1, TBAR
Eighty2 .byte 0, 80, 160

; TurnLines: the turn's five lines, and which boards to show.
        SUBROUTINE
TurnLines
        ldx #S_LAST             ; who led last: the second town if this is under 0
        jsr ARd
        asl
        lda #0
        rol
        sta CWHO
        ldx #S_FLIP
        jsr ARd
        ldy #LINE_TURN+6        ; WENT AHEAD
        cmp #0
        bne .when
        lda CWHO                ; the lead never changed hands: when that town gained most
        asl
        clc
        adc #S_UP+1
        tax
        jsr ARd
        ldy #LINE_TURN+7        ; PULLED AWAY
        cmp #0
        bne .when
        lda #1
.when   sta TMP                 ; the month
        lda CTimes5,y
        sta MTEXT+3
        ldx #S_TMON             ; (kept for the report)
        lda TMP
        jsr AWr
        ldy #LINE_TURN+1
        lda TMP
        cmp #CARD_T1+1
        bcc .third
        iny
        cmp #CARD_T2+1
        bcc .third
        iny
.third  lda CTimes5,y
        sta MTEXT+1
        lda #LINE_TURN*5
        sta MTEXT
        lda #[LINE_TURN+8]*5
        sta MTEXT+4
        lda CWHO
        clc
        adc #LINE_TURN+4
        tay
        lda CTimes5,y
        sta MTEXT+2
        lda #0                  ; the boards: two each side of the one nearest the month
        sta CFROM
        ldx #S_ROOM
        jsr ARd
        cmp #1
        bne .none               ; none were kept
        lda MONTH
        jsr Div5
        sta CTO                 ; the last one kept
        beq .none
        lda TMP
        clc
        adc #2
        jsr Div5
        bne .one
        lda #1
.one    cmp CTO
        bcc .near
        lda CTO
.near   sta TMP
        sec
        sbc #2
        beq .low
        bcs .from
.low    lda #1
.from   sta CFROM
        lda TMP
        clc
        adc #2
        cmp CTO
        bcs .none
        sta CTO
.none   lda #0                  ; the menu, from the next frame
        sta CPAGE
        lda #4
        sta MROW
        lda #S_TURN
        jmp KeepLines
Div5    ldy #0
.five   cmp #5
        bcc .rem
        sbc #5
        iny
        bne .five
.rem    tya
        rts

; ShowStep: every frame a kept board is on the screen. Fire: the next.
; ShowLoad: board A, from its RAM bank to the game's, a few lots a frame;
; a lot that is not as it was is marked to be drawn.
        SUBROUTINE
ShowStep
        lda CSCAN
        bne .load
        lda btnNew
        bpl .out
        lda SHOW
        cmp CTO
        bcs .last
        adc #1                  ; (carry is clear)
        bne ShowLoad
.last   lda #SNAP_LAST
ShowLoad
        sta SHOW
        lda #1
        sta CSCAN
        lda #SND_TAP
        sta SND
.out    rts
.load   lda SHOW
        ldy #SNAP_BANK          ; three boards to a bank
.third  cmp #3
        bcc .where
        sbc #3
        iny
        bne .third
.where  tax
        lda Eighty2,x
        sta SV
        sty TMPX
.lot    TIME_LEFT 8
        bcc .out
        lda CSCAN
        clc
        adc SV
        tax
        dex
        ldy TMPX
        jsr RdB
        sta LD                  ; the lot as it was kept
        ldx CSCAN
        dex
        jsr Rd0
        cmp LD
        bne .draw
        lda CALL
        beq .next
.draw   lda LD
        jsr Wr0
        txa
        clc
        adc #G_EXT
        tax
        jsr Rd0
        ora #$80
        jsr Wr0
.next   inc CSCAN
        lda CSCAN
        cmp #NLOTS+1
        bcc .lot
        lda #0                  ; all of it: the board is looked through again, and the bars drawn
        sta CSCAN
        sta CALL
        sta DP
        sta HUDN
        ldx SHOW
        cpx #SNAP_LAST
        beq .end
        sta MONEY               ; the bars as they were: the time, and who led. No money is shown
        sta MONEY+1
        sta PEOPLE
        sta PEOPLE+1
        lda SnapBlocks,x
        sta TBAR
        lda CTimes5,x
        clc
        adc #S_HIST
        tax
        jsr ARd
        cmp #0
        bmi .east
        sta PEOPLE
        rts
.east   eor #$FF
        clc
        adc #1
        sta PEOPLE+1
        rts
.end    sta SHOW                ; the board as it ended: the bars back, and the words
        sta MI
        lda #4
        sta TMP
.back   lda TMP
        clc
        adc #S_SAVE
        tax
        jsr ARd
        ldx TMP
        ldy SaveAt,x
        sta $00,y
        dec TMP
        bpl .back
        rts
        include "after.inc"
