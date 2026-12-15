; The report card, after a game. Fire, once the words that say who won are
; up, counts the board (a few lots a frame), works out five lines of words
; and shows them on a screen of their own (CardKernel); fire again goes
; back to the board. tools/gen.py's card() is the same sums in Python.
;
;   why it was won: the last hall taken; or the crossroads (their people
;     were the whole margin); or the land (6 more lots taken than lost);
;     or, if none of those, houses
;   HOMES  the town's people
;   TRADE  shops with three houses each to buy from them, 4 at most
;   FIGHT  lots taken from the rival, against lots lost to it
;   ROADS  crossroads built on
;
; The card is the player's in a one-player game, and the winner's with two.
; What it counts is kept in variables the game has finished with:
CH      = RPT                   ; each town's built houses
CS      = PB                    ;   its built shops, not cut off
CR      = ML                    ;   and its crossroads (ML, MK)
CSCAN   = COST                  ; 0, or the lot the count has reached, and one
CWHO    = PEND+1                ; whose card it is
CGS     = TICK                  ; while the card shows: how the game ended (GS)
S_TAKEN = 0                     ; in the game's third 256 bytes: lots each town took
        SUBROUTINE
Over    lda GS
        cmp #7
        bne .board
        jmp CardInput
.board  lda CSCAN
        bne .scan
        lda btnNew
        bpl .out
        lda QN                  ; (the board is still being drawn: its list is where the lines go)
        bne .out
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
        jsr Rd1
        sta pbuf
        inx
        jsr Rd1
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
.why    lda Times5,y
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
.homes  lda Times5,y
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
        lda Times5,y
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
        lda Times5,y
        sta MTEXT+3
        lda #3                  ; ROADS
        sec
        sbc CR,x
        clc
        adc #CARD_REASONS+12
        tay
        lda Times5,y
        sta MTEXT+4
        lda #4                  ; the first line is the one lit
        sta MROW
        lda #0
        sta CSCAN
        lda #7
        sta GS
        rts

; CardInput: every frame the card shows.
        SUBROUTINE
CardInput
        ldx #<CardCol
        ldy #>CardCol
        lda #0
        sta TMP
        lda SWCHB
        and #$08
        bne .col
        ldx #<CardBW
        ldy #>CardBW
        lda #3
        sta TMP
.col    stx MCOL
        sty MCOL+1
        lda #$80|SL_CARD
        sta hudstop
        lda CGS                 ; the first line in the winner's colour,
        sec
        sbc #3
        clc
        adc TMP
        tax
        lda CardHue,x
        sta MHI
        lda CWHO                ; the marks in the colour of the town they are for
        clc
        adc TMP
        tax
        lda CardHue,x
        sta MDIM
        lda btnNew
        bpl .stay
        lda CGS                 ; fire: the board again
        sta GS
.stay   rts
CardHue .byte COL_WEST, COL_EAST, $0E, BW_WEST, BW_EAST, $0E
