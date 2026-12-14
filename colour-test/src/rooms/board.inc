; Board: the land, 10 lots by 8, each a letter of playfield blocks. The
; stick moves a cursor from lot to lot. Fire gives the lot to the next
; owner. SELECT makes it the next size, or with the right difficulty switch
; at A the next kind. RESET lays the sample position out again.
; The picture is made of 768 bytes in cartridge RAM that ColKernel, in the
; fixed slice, reads line by line. BoardDraw writes one lot's share of them.

B_SEED_TICKS    = 12            ; laying out 10 lots
B_DRAW_TICKS    = 46            ; drawing one lot

; Called once when the room is entered. The picture is already clear.
        SUBROUTINE
BoardInit
        lda #0
        sta SEEDN
        sta QN
        sta SND
        sta CX                  ; the cursor starts in the top left corner, A1
        sta CY
        sta DP
        lda #$0F
        sta TD
        lda #1
        sta RPT
        sta BLINK
        rts

; Called twice a frame. A = 0 the first time: read the controls then.
        SUBROUTINE
BoardWork
        cmp #0
        bne .units
        jsr BoardSwitches
        jsr BoardInput
        jsr BoardTick
.units  lda SEEDN               ; first the sample position, 12 lots a unit
        cmp #NLOTS
        bcs .draw
        TIME_LEFT B_SEED_TICKS
        bcc .out
        jsr BoardSeed
        jmp .units
.draw   lda QN                  ; lots that changed come first
        beq .full
        TIME_LEFT B_DRAW_TICKS
        bcc .out
        dec QN
        ldx QN
        lda Q,x
        jsr BoardDraw
        jmp .draw
.full   lda DP                  ; then the whole board, if it is being drawn
        cmp #NLOTS
        bcs .text
        TIME_LEFT B_DRAW_TICKS
        bcc .out
        lda DP
        jsr BoardDraw
        inc DP
        jmp .draw
.text   lda TD                  ; then the text, half a line a unit
        beq .out
        TIME_LEFT TEXT_TICKS+6
        bcc .out
        jsr BoardText
        jmp .text
.out    rts

        SUBROUTINE
BoardSeed
        lda #10
        sta TMP
.l      ldx SEEDN
        lda Sample,x
        jsr BoardWr
        inc SEEDN
        dec TMP
        bne .l
        rts

; The colours. Dark until the whole board has been drawn once. TV type:
; colour is yellow and blue, black and white is light and dim.
        SUBROUTINE
BoardSwitches
        ldx #0
        ldy #0
        lda #0
        sta COLUBK
        lda DP
        cmp #NLOTS
        bcc .set
        lda SWCHB
        and #$08
        beq .bw
        ldx #COL_WEST
        ldy #COL_EAST
        lda #COL_MARK
        bne .set
.bw     ldx #BW_WEST
        ldy #BW_EAST
        lda #BW_MARK
.set    stx colW
        sty colE
        sta colN
        lda SWCHB               ; right difficulty: B is pictures, A is letters.
        and #$80                ; When it changes the whole board is drawn again
        cmp MODE
        beq .same
        sta MODE
        lda #0
        sta DP
.same
        inc FR
        lda #RAM_DL
        bit SWCHB               ; left difficulty at A: filled letters. Every other frame
        bvc .bank               ; the towns' lines change over, so a letter is lit on
        lda FR                  ; every line, half the time
        lsr
        lda #RAM_DL
        bcc .bank
        stx colE
        sty colW
        lda #RAM_DL2
.bank   sta dlbank
        rts

; The cursor blinks, and a sound ends.
        SUBROUTINE
BoardTick
        inc BLINK
        lda BLINK
        and #$0F
        bne .snd
        jsr BoardQueueCur
.snd    lda SND
        beq .out
        dec SND
        bne .out
        lda #0
        sta AUDV0
.out    rts

; BoardCur: X and A = the cursor's lot, CY times 12 and CX.
        SUBROUTINE
BoardCur
        lda CY
        asl
        sta TMP                 ; CY times 2
        asl
        asl                     ; times 8
        clc
        adc TMP
        adc CX
        tax
        rts

; BoardQueueCur: draw the cursor's lot again soon. More than the queue
; holds are let go.
        SUBROUTINE
BoardQueueCur
        jsr BoardCur
        ldx QN
        cpx #Q_SIZE
        bcs .no
        sta Q,x
        inc QN
.no     rts

; The controls.
        SUBROUTINE
BoardInput
        lda SEEDN
        cmp #NLOTS
        bcs .go
.done   rts
.go     lda btnNew
        and #$01                ; RESET: the sample position again
        beq .noreset
        lda #ROOM_BOARD
        sta nextroom
        rts
.noreset
        lda btnNew
        and #$02                ; SELECT: the next size, or the next kind
        beq .nosel
        jmp BoardNextThing
.nosel  lda btnNew
        bpl .stick
        jmp BoardNextOwner      ; fire: the next owner
.stick  lda joy
        bne .push
        lda #1                  ; nothing pushed
        sta RPT
        rts
.push   lda joyNew
        bne .first
        dec RPT                 ; held: move again after a wait
        bne .done
        lda #6
        bne .move
.first  lda #16
.move   sta RPT
        jsr BoardQueueCur       ; where the cursor was
        lda joy
        bpl .nr                 ; bit 7: right
        lda CX
        cmp #9
        bcs .nr
        inc CX
.nr     bit joy
        bvc .nl                 ; bit 6: left
        lda CX
        beq .nl
        dec CX
.nl     lda joy
        and #$20                ; down
        beq .nd
        lda CY
        cmp #7
        bcs .nd
        inc CY
.nd     lda joy
        and #$10                ; up
        beq .nu
        lda CY
        beq .nu
        dec CY
.nu     lda #1                  ; show the cursor at once where it lands
        sta BLINK
        jsr BoardQueueCur
BoardNamed
        lda TD
        ora #$0C                ; the line about the lot under the cursor
        sta TD
        rts

; BoardNextOwner: nobody, the western town, the eastern town. A lot given
; to a town keeps its kind and size and is no longer cut off. A lot given
; back to nobody is bare.
        SUBROUTINE
BoardNextOwner
        jsr BoardCur
        jsr BoardRd
        sta SV
        and #$30
        clc
        adc #$10
        cmp #$30
        bcc .keep
        lda #0
        beq BoardChanged
.keep   sta TMP
        lda SV
        and #$0F
        ora TMP
; BoardChanged: A to the cursor's lot, X. Draw it, name it, tap.
BoardChanged
        jsr BoardWr
        jsr BoardQueueCur
        jsr BoardNamed
        lda #8
        sta AUDC0
        lda #10
        sta AUDF0
        lda #4
        bne BoardSound
BoardNo lda #6                  ; a low note: not here
        sta AUDC0
        lda #24
        sta AUDF0
        lda #10
BoardSound
        sta SND
        lda #6
        sta AUDV0
        rts

; BoardNextThing: on a town's lot only: marked, size 1, 2, 3, size 3 cut
; off, then the next kind, marked, and so on round the four kinds.
        SUBROUTINE
BoardNextThing
        jsr BoardCur
        jsr BoardRd
        sta SV
        and #$30
        beq BoardNo
        bit SV
        bvc .grow
        lda SV                  ; cut off: the next kind, marked, and joined
        and #$BC
        clc
        adc #$04
        and #$0C
        sta TMP
        lda SV
        and #$B0
        ora TMP
        jmp BoardChanged
.grow   lda SV
        and #$03
        cmp #$03
        beq .cut
        inc SV
        lda SV
        bne BoardChanged
.cut    lda SV
        ora #$40
        bne BoardChanged

; BoardDraw: write lot A's share of the lines, with the cursor's bars if
; it is there and showing.
        SUBROUTINE
BoardDraw
        sta PP
        tax
        jsr BoardRd
        sta SV
        lda PP                  ; the lot's column and row: PP over 10
        ldy #0
        sec
.div    cmp #10
        bcc .place
        sbc #10
        iny
        bne .div
.place  sta PC
        tya
        asl
        asl
        asl
        sta prow
        ldx PC
        lda ColReg,x
        sta preg
        lda ColRev,x
        sta FREV
        lda ColHigh,x
        sta FHIGH
        lda ColKeep,x
        sta pkeep
        ldx PP                  ; the tile: nobody's land is 32 to 35
        lda SV
        and #$30
        bne .town
        lda Land,x
        ora #$20
        bne .tile
.town   lda SV
        and #$0F
        bit SV
        bvc .tile
        ora #$10                ; cut off
.tile   asl                     ; times 6
        sta TMP
        asl
        clc
        adc TMP
        sta GI
        clc
        adc #5
        tax
        ldy #5
.g      bit MODE
        bmi .abc
        lda Picture,x
        bcc .got                ; carry is clear from the sum above
.abc    lda Glyph,x
.got
        jsr BoardPlace
        sta PG,y
        dex
        dey
        bpl .g
        ldx #15
        lda #0
.z      sta pbuf,x
        dex
        bpl .z
        lda SV
        and #$30
        cmp #$20
        beq .east               ; the eastern town's: no western lines
        ldx #4
.w      lda PG,x
        sta pbuf,x
        dex
        bpl .w
        lda PG+5
        sta pbuf+6
.east   lda SV
        and #$30
        cmp #$10
        beq .marks              ; the western town's: no eastern lines
        ldx #4
.e      lda PG,x
        sta pbuf+8,x
        dex
        bpl .e
        lda PG+5
        sta pbuf+14
.marks  ldx PP
        lda Land,x
        cmp #3
        bne .cur
        lda #%0111              ; white under a crossroads
        jsr BoardPlace
        sta pbuf+5
.cur    lda BLINK
        and #$10
        bne .put
        jsr BoardCur
        cpx PP
        bne .put
        lda #%1111              ; the cursor's bars
        jsr BoardPlace
        sta pbuf+7
.put    lda #RAM_DL
        sta pbank
        jsr PutLot
        ldx #6                  ; and again with the towns' lines changed over: rows 0 to 4 and 6.
.swap   cpx #5                  ; rows 5 and 7, the white lines, stay
        beq .next
        lda pbuf,x
        ldy pbuf+8,x
        sty pbuf,x
        sta pbuf+8,x
.next   dex
        bpl .swap
        lda #RAM_DL2
        sta pbank
        jmp PutLot

; BoardPlace: four blocks in A, bit 0 the left one, to where this lot's
; column keeps them in its playfield byte. Keeps X and Y.
        SUBROUTINE
BoardPlace
        bit FREV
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

; BoardText: draw one of the half lines asked for in TD.
        SUBROUTINE
BoardText
        lda TD
        lsr
        bcc .t1
        lda TD                  ; the top line's left half
        and #$FE
        sta TD
        lda #<Status
        ldy #>Status
        ldx #0
        beq .top
.t1     lsr
        bcc .t2
        lda TD                  ; and its right half
        and #$FD
        sta TD
        lda #<(Status+12)
        ldy #>(Status+12)
        ldx #12
.top    sta tptr
        sty tptr+1
        lda #ST_ROW
        jmp .line
.t2     lsr
        bcc .t3
        lda TD                  ; the lot's name, what is on it, and its size
        and #$FB
        sta TD
        clc
        lda CX
        adc #"A"
        sta TB
        clc
        lda CY
        adc #"1"
        sta TB+1
        lda #" "
        sta TB+2
        sta TB+9
        sta TB+10
        sta TB+11
        jsr BoardCur
        jsr BoardRd
        sta SV
        and #$30
        bne .town
        lda Land,x              ; nobody's: the land, after the four kinds
        clc
        adc #4
        bne .thing
.town   lda SV
        and #$03
        clc
        adc #"0"
        sta TB+10
        lda SV
        and #$0C
        lsr
        lsr
.thing  asl                     ; times 6
        sta TMP
        asl
        adc TMP
        tax
        ldy #0
.l6     lda Thing6,x
        sta TB+3,y
        inx
        iny
        cpy #6
        bne .l6
        ldx #0
        beq .tb
.t3     lda TD                  ; whose it is, and whether it is cut off
        and #$F7
        sta TD
        jsr BoardCur
        jsr BoardRd
        sta SV
        and #$30
        beq .who                ; nobody's: 0
        lsr
        lsr
        lsr
        lsr
        bit SV
        bvc .who
        clc
        adc #2                  ; cut off: 3 and 4
.who    asl                     ; times 12
        asl
        sta TMP
        asl
        adc TMP
        tax
        ldy #0
.l12    lda Owner12,x
        sta TB,y
        inx
        iny
        cpy #12
        bne .l12
        ldx #12
.tb     lda #TB
        sta tptr
        lda #0
        sta tptr+1
        lda #KN_ROW
.line   sta trow
        stx tcol
        lda #12
        sta tlen
        jmp DrawStr
