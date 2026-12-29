; Drawing: a lot's share of the board's lines, and the bars. This slice is
; called from the game's through Far, in the fixed slice.

; LotDraw: write lot PP's share of the lines, with the cursor's bars if it
; is there and showing.
        SUBROUTINE
LotDraw ldx PP
        jsr Rd0
        sta SV
        lda PP
        clc
        adc #G_LAND
        tax
        jsr Rd0
        and #$03
        sta LD
        ldx #15
        lda #0
.z      sta pbuf,x
        dex
        bpl .z
        lda PP                  ; its row and column: PP over 10
        ldy #0
        sec
.div    cmp #10
        bcc .where
        sbc #10
        iny
        bne .div
.where  tax
        tya
        asl
        asl
        asl
        sta prow
        lda ColReg,x
        sta preg
        lda ColRev,x
        sta FREV
        lda ColHigh,x
        sta FHIGH
        lda ColKeep,x
        sta pkeep
        ldx #$FF                ; whose colours: nobody's land is drawn in both
        stx MW
        stx ME
        inx
        lda SV
        and #$30
        bne .town
        lda LD                  ; the tile: nobody's land is 32 to 35
        ora #$20
        bne .tile
.town   cmp #$10
        bne .east
        stx ME                  ; the western town's: no eastern lines
        beq .kind
.east   stx MW
        bit SETS                ; fog, in a one-player game not yet over: a plain square,
        bpl .kind               ; unless it is a hall
        bit OPT
        bmi .kind
        lda GS
        cmp #2
        bne .kind
        lda SV
        and #$0C
        cmp #$0C
        beq .kind
        lda #FOG_TILE
        bne .tile
.kind   lda SV
        and #$0F
        bit SV
        bvc .tile
        ora #$10                ; cut off
.tile   asl                     ; times 6
        sta TMP
        asl
        clc
        adc TMP
        adc #4
        tax
        ldy #4
.g      lda Picture,x
        jsr Place
        sta TMP
        and MW
        sta pbuf,y
        lda TMP
        and ME
        sta pbuf+8,y
        dex
        dey
        bpl .g
        lda LD
        cmp #3
        bne .cur
        lda #%0111              ; white under a crossroads
        jsr Place
        sta pbuf+5
.cur    lda BLINK
        and #$10
        bne .put
        ldy #0                  ; the cursors' bars: the first town's whole, the second's broken
        lda CUR
        cmp PP
        bne .cur2
        ldy #%1111
.cur2   lda CUR+1
        cmp PP
        bne .bars
        bit SETS                ; (in fog the rival's cursor is not shown)
        bpl .mine
        bit OPT
        bpl .bars
.mine
        tya
        ora #%0101
        tay
.bars   tya
        beq .put
        jsr Place
        sta pbuf+7
.put    lda #RAM_DL
        sta pbank
        jsr PutLot
        ldx #4                  ; and again with the towns' pictures changed over
.swap   lda pbuf,x
        ldy pbuf+8,x
        sty pbuf,x
        sta pbuf+8,x
        dex
        bpl .swap
        lda #RAM_DL2
        sta pbank
        jmp PutLot

; Banner: piece MI of the words at the end of the game. Pieces 0 to 11
; are the two lines of words, one of the six playfield bytes at a time, in
; the winner's colour, over two rows of lots. Pieces 12 to 17 are the white
; line above them, put into the row of lots over those and nothing else of
; it changed. The white line below is part of the second line of words.
        SUBROUTINE
Banner  ldx #15
        lda #0
.z      sta pbuf,x
        dex
        bpl .z
        lda MI
        cmp #12
        bcs .line
        ldx #0                  ; which line of words, and which playfield byte
        cmp #6
        bcc .top
        sbc #6
        inx
.top    sta preg
        stx TMP
        txa
        asl
        asl
        asl
        adc #BANNER_ROW*8
        sta prow
        lda #0
        sta pkeep
        lda GS
        sec
        sbc #3
        asl
        adc TMP                 ; ending times 2, and the line
        tax
        lda Thirty,x
        clc
        adc preg
        tax
        ldy #0
.k      lda BannerText,x
        sta pbuf,y              ; on both towns' lines, which RowEnd makes white
        sta pbuf+8,y
        txa
        clc
        adc #6
        tax
        iny
        cpy #5
        bne .k
        lda TMP
        beq .put
        ldx preg                ; under the second line of words
        lda Whole,x
        sta pbuf+5
        bne .put
.line   sbc #12
        sta preg
        tax
        lda #[BANNER_ROW-1]*8
        sta prow
        lda #$FF
        sta pkeep
        lda Whole,x
        sta pbuf+5
.put    lda #RAM_DL
        sta pbank
        jsr PutLot
        ldx #4
.swap   lda pbuf,x
        ldy pbuf+8,x
        sty pbuf,x
        sta pbuf+8,x
        dex
        bpl .swap
        lda #RAM_DL2
        sta pbank
        jmp PutLot

; RowEnd: the end of ColKernel's dark line after each row of lots: Y is the
; next row's. The words that say who won are white, so the lines of the two
; rows they take are, while they show, and the towns' colours after them.
; There are 36 cycles for it.
RowEnd  cpy #64
        beq .last
        cpy #BANNER_ROW*8
        beq .words
        cpy #[BANNER_ROW+2]*8
        bne .on
        lda hudW
        ldx hudE
        ldy dlbank              ; (in a filled picture's other frame they change places)
        cpy #RAM_DL
        beq .as
        lda hudE
        ldx hudW
.as     sta colW
        stx colE
        ldy #[BANNER_ROW+2]*8
.on     jmp ColOn
.words  lda GS
        cmp #3
        bcc .on
        lda SHOW                ; not over the game shown again,
        bne .on
        lda MI                  ; nor until they are all there
        cmp #BANNER_STEPS
        bne .on
        lda #COL_MARK
        sta colW
        sta colE
        bne .on
.last   jmp ColEnd
Thirty  .byte 0, 30, 60, 90, 120, 150
Whole   .byte $F0, $FF, $FF, $F0, $FF, $FF      ; every block lit: PF0 shows only its high four bits
BANNER_ROW = 3

; Place: four blocks in A, bit 0 the left one, to where this lot's column
; keeps them in its playfield byte. Keeps X and Y.
        SUBROUTINE
Place   bit FREV
        bpl .high
        stx TMPX
        tax
        lda Rev4,x
        ldx TMPX
.high   bit FHIGH
        bpl .out
        asl
        asl
        asl
        asl
.out    rts

; HudBand: band HUDN of the bars, to the RAM ColKernel reads. Six bytes:
; the playfield's three for the left half, the western town's, and three
; for the right, the eastern's. ../colour-test/tools/colour.py, hud_bands,
; is the same thing in Python.
;   time       a white bar that shrinks to the middle
;   ahead      a bar from the middle towards the town with more people,
;              a block for 2 people of lead
;   pointer    a white line over the picture of what fire builds and one
;              under it, the picture's width, that come and go with the
;              cursors. The second town's is broken, as its cursor is
;   pictures   house, shop, works, hall, from the screen's edge inwards.
;              One the town cannot pay for is drawn broken
;   money      fills the four blocks under a picture as the town's money
;              climbs from the last price to that picture's
        SUBROUTINE
HudBand lda #0
        ldx #5
.z      sta pbuf,x
        dex
        bpl .z
        ldx HUDN
        lda HudKind,x
        sta TMP                 ; what the band shows
        bne .some
        jmp .write
.some   cmp #1
        bne .lead
        ldx TBAR                ; time
        jsr .midw
        jsr .mide
        jmp .write
.lead   cmp #2
        bne .side
        lda PEOPLE              ; who is ahead
        sec
        sbc PEOPLE+1
        bne .ahead
        jmp .write
.ahead  bcc .elead
        adc #0                  ; half the lead, rounded up: carry is set
        lsr
        jsr .most
        jsr .midw
        jmp .write
.elead  eor #$FF                ; the lead is minus this: turned round it is one less
        adc #2                  ; so 2 more, then halve. Carry is clear
        lsr
        jsr .most
        jsr .mide
        jmp .write
.side   ldx #1                  ; the other bands: each town's four pictures' worth
.town   stx PL
        ldy #3
.nib    lda TMP
        cmp #3
        bne .pic
        lda BLINK               ; the pointer: it comes and goes with the cursors
        and #$10
        bne .blank
        tya
        cmp TOOL,x
        bne .blank
        lda PtrBar,x
        bne .got
.blank  lda #0
        beq .got
.pic    cmp #9
        beq .money
        sbc #3                  ; a row of the picture, 0 to 4: carry is clear, so one more off
        sta TMPX
        lsr
        bcc .whole              ; rows 0, 2 and 4 are always drawn
        lda MONEY,x
        cmp PriceHud,y
        lda #0
        bcc .got                ; cannot pay: rows 1 and 3 are left out
.whole  sty SV
        lda PicAt,y             ; the full-size picture of kind Y
        clc
        adc TMPX
        tay
        lda Picture,y
        ldy SV
        bpl .got
.money  lda MONEY,x
        cmp #30
        bcc .m30
        lda #30
.m30    sty SV
        tay
        lda MoneyBlocks,y       ; blocks of the 16 that are filled
        ldy SV
        sec
        sbc Times4,y
        bcs .mpos
        lda #0
.mpos   cmp #4
        bcc .mfew
        lda #4
.mfew   sty SV
        tay
        lda Fill4,y
        ldy SV
.got    sta pbuf+8,y
        dey
        bpl .nib
        txa
        bne .eside
        lda pbuf+8              ; the western town's, from the left edge
        asl
        asl
        asl
        asl
        sta pbuf
        ldy pbuf+9
        lda Rev4,y
        asl
        asl
        asl
        asl
        ldy pbuf+10
        ora Rev4,y
        sta pbuf+1
        lda pbuf+11
        sta pbuf+2
        jmp .write
.eside  lda pbuf+11             ; the eastern town's, from the right edge
        asl
        asl
        asl
        asl
        ora pbuf+10
        sta pbuf+4
        ldy pbuf+8
        lda Rev4,y
        asl
        asl
        asl
        asl
        ldy pbuf+9
        ora Rev4,y
        sta pbuf+5
        dex
        bmi .write
        jmp .town
.write  lda HUDN
        sta TMP
        ldx #0
.w      stx TMPX
        lda pbuf,x
        ldx TMP
        jsr WrH
        txa
        clc
        adc #16
        sta TMP
        ldx TMPX
        inx
        cpx #6
        bne .w
        rts
.most   cmp #20                 ; a bar is 20 blocks at most
        bcc .m
        lda #20
.m      tax
        rts
.midw   lda MidWA,x
        sta pbuf
        lda MidWB,x
        sta pbuf+1
        lda MidWC,x
        sta pbuf+2
        rts
.mide   lda MidEA,x
        sta pbuf+3
        lda MidEB,x
        sta pbuf+4
        lda MidEC,x
        sta pbuf+5
        rts
PtrBar  .byte %0111, %0101      ; the pointers: the first town's whole, the second's broken, as their cursors
PicAt   .byte 18, 42, 66, 90    ; where in Picture a kind's full-size picture is
Times4  .byte 0, 4, 8, 12
Fill4   .byte %0000, %0001, %0011, %0111, %1111
