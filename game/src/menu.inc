; The title and the options, drawn on the board's own lines in the letters
; the end of a game uses. Eight rows, as the board has eight rows of lots:
;
;   1  COUNTY           4  1 PLAYER, or 2 PLAYERS
;   2  SEAT             5  EASY, NORMAL or HARD: the computer rival
;                       6  GAME A, or GAME B (a town may be bigger before it pays for its size)
;                       7  LAND and its number
;
; The stick up and down chooses a row of 4 to 7, which gets a white line
; under it; left and right change it. SELECT is the next row. Fire or RESET
; starts the game. While it shows, the game's variables are free:
MROW    = CUR           ; the row chosen
MDIRTY  = DP            ; a bit for each row to be drawn again
MPIECE  = MI            ; the next of the six playfield bytes of the lowest of those
MCLEAR  = HUDN          ; the bars are wiped first, a playfield byte at a time: 6 is done
MR      = FREV          ; scratch: the row being drawn
ML_     = FHIGH         ;   and its line of words. $FF: none

        SUBROUTINE
MenuInput
        lda btnNew
        bpl .nofire
        lda #ROOM_PLAY          ; fire: the game
        sta nextroom
        rts
.nofire and #$02
        beq .stick
        lda #$20                ; SELECT: down a row
        bne .ud
.stick  lda joyNew
        and #$30
        beq .lr
.ud     sta TMP
        ldx MROW
        jsr Again
.step   lda TMP
        and #$20
        beq .up
        inx
        cpx #8
        bcc .set
        ldx #4
        bne .set
.up     dex
        cpx #4
        bcs .set
        ldx #7
.set    cpx #5                  ; two players: no rival to set
        bne .ok
        bit OPT
        bmi .step
.ok     stx MROW
        jmp Again
.lr     lda joyNew
        and #$C0
        bne .new
        lda joy                 ; held: the land's number runs on
        and #$C0
        beq .none
        ldx MROW
        cpx #7
        bne .none
        dec RPT
        bne .none
        ldy #4
        bne .act
.new    ldy #20
.act    sty RPT
        sta TMP                 ; bit 7: right
        ldx MROW
        jsr Again
        cpx #4
        bne .n4
        lda OPT
        eor #$80
        sta OPT
        ldx #5
        jmp Again
.n4     cpx #5
        bne .n5
        bit TMP
        bmi .more
        lda OPT
        and #$03
        beq .none
        dec OPT
.none   rts
.more   lda OPT
        and #$03
        cmp #2
        bcs .none
        inc OPT
        rts
.n5     cpx #6
        bne .n6
        lda OPT
        eor #$40
        sta OPT
        rts
.n6     bit TMP
        bmi .next
        dec LANDN
        bne .none
        dec LANDN               ; before 1 comes 255
        rts
.next   inc LANDN
        bne .none
        inc LANDN
        rts

; Again: row X is to be drawn again. Keeps X.
Again   lda MDIRTY
        ora RowBit,x
        sta MDIRTY
        lda #0
        sta MPIECE
        rts
RowBit  .byte 1, 2, 4, 8, 16, 32, 64, 128

; MenuDraw: wipe the next part of the bars, or draw the next piece of the
; lowest row that waits, while there is the time.
        SUBROUTINE
MenuDraw
        lda MCLEAR
        cmp #6
        bcs .rows
        TIME_LEFT 14
        bcc .out
        lda MCLEAR
        asl
        asl
        asl
        asl
        tax
        lda #16
        sta TMP
.c      lda #0
        jsr WrH
        inx
        dec TMP
        bne .c
        inc MCLEAR
.out    rts
.rows   lda MDIRTY
        beq .out
        TIME_LEFT MENU_TICKS
        bcc .out
        ldx #0
        lda MDIRTY
.f      lsr
        bcs .got
        inx
        bne .f
.got    stx MR
        txa
        asl
        asl
        asl
        sta prow
        lda MPIECE
        sta preg
        lda #0
        sta pkeep
        sta pbuf+5
        sta pbuf+6
        sta pbuf+7
        sta pbuf+13
        sta pbuf+14
        sta pbuf+15
        ldy #$FF                ; the colours: the title and the row chosen in both towns',
        cpx #3                  ; the rest in the first's
        bcc .both
        cpx MROW
        beq .both
        iny
.both   sty ME
        lda RowLine,x           ; which words
        bmi .have
        cpx #4
        bne .r5
        bit OPT
        bpl .have
        lda #3
        bne .have
.r5     cpx #5
        bne .r6
        lda #$FF
        bit OPT
        bmi .have
        lda OPT
        and #$03
        clc
        adc #4
        bne .have
.r6     cpx #6
        bne .have
        bit OPT
        bvc .have
        lda #8
.have   sta ML_
        tax
        bmi .blank
        lda LineLo,x
        sta rp
        lda LineHi,x
        sta rp+1
        ldy MPIECE
        ldx #0
.k      lda (rp),y
        sta pbuf,x
        and ME
        sta pbuf+8,x
        tya
        clc
        adc #6
        tay
        inx
        cpx #5
        bne .k
        beq .digits
.blank  ldx #4
        lda #0
.z      sta pbuf,x
        sta pbuf+8,x
        dex
        bpl .z
.digits lda ML_                 ; the land's number, in the last two playfield bytes
        cmp #9
        bne .line
        lda MPIECE
        cmp #4
        bcc .line
        lda #0                  ; hundreds, tens and units, each times 5
        sta SV
        sta LD
        lda LANDN
.h      cmp #100
        bcc .t
        sbc #100
        inc SV
        bne .h
.t      cmp #10
        bcc .u
        sbc #10
        inc LD
        bne .t
.u      sta PP
        asl
        asl
        adc PP
        sta PP
        lda SV
        asl
        asl
        adc SV
        sta SV
        lda LD
        asl
        asl
        adc LD
        sta LD
        ldy #4
.d      lda MPIECE
        cmp #5
        beq .last
        tya
        clc
        adc SV
        tax
        lda DigA,x
        sta TMP
        tya
        clc
        adc LD
        tax
        lda DigB,x
        ora TMP
        bcc .or
.last   tya
        clc
        adc PP
        tax
        lda DigC,x
.or     ora pbuf,y
        sta pbuf,y
        and ME
        sta pbuf+8,y
        dey
        bpl .d
.line   ldx MR                  ; the white line under the row chosen
        cpx MROW
        bne .put
        ldx MPIECE
        lda MWhole,x
        sta pbuf+7
.put    lda #RAM_DL
        sta pbank
        jsr PutLot
        ldx #4                  ; and again with the towns' lines changed over
.swap   lda pbuf,x
        ldy pbuf+8,x
        sty pbuf,x
        sta pbuf+8,x
        dex
        bpl .swap
        lda #RAM_DL2
        sta pbank
        jsr PutLot
        inc MPIECE
        lda MPIECE
        cmp #6
        bcc .more
        lda #0
        sta MPIECE
        ldx MR
        lda MDIRTY
        eor RowBit,x
        sta MDIRTY
.more   jmp .rows
; a row's words: bit 7, none; rows 4 to 6 go by the options
RowLine .byte $FF, 0, 1, $FF, 2, 4, 7, 9
MWhole  .byte $F0, $FF, $FF, $F0, $FF, $FF
