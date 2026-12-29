; The month's sums: Game.pass_month in ../model/game.py, in pieces, a few
; frames' worth. MonthStep is called through Far while MS is not 0, and
; does as much as the frame's spare time allows. It comes back with the
; carry set if it finished a pass, and so may be called again at once, and
; clear if it ran out of time. No lot is marked while the
; sums are being done: a mark made then waits until they end (PEND).
;
; The passes, in the model's order:
;   1, 2  supply: a flood from each built hall through its town's lots. A
;         lot the flood reached has bit 7 set
;   3     for each lot: cut off or not, from that bit; and what it adds to
;         its town's counts (ACC)
;   4     each town's money, from the counts
;   5     growth: a lot is built on, or grows, by the dice. The works of a
;         town that could not pay drop a size instead
;   6     the border: each lot's defence and the attack on it. A lot that
;         falls has bit 7 set, and nothing is changed yet
;   7     the lots that fell change hands; months of safety and of rally
;         run down; the people are counted
;   8     the end of the game, or the next month

A_INCOME        = 0             ; ACC, for the first town; the second's are 4 on
A_SHOPS         = 1             ;   its built, joined shops
A_HOUSES        = 2             ;   houses
A_BUILT         = 3             ;   lots built on, joined or not
A_CUT           = 8             ;   and lots cut off, for the report

        SUBROUTINE
MonthStep
        lda MS
        asl
        tax
        lda Steps-1,x
        pha
        lda Steps-2,x
        pha
        rts
Steps   .word Seed-1, Flood-1, Money-1, Pay-1, Grow-1, Border-1, Apply-1, End-1

; Smudge: lot X must be drawn again. Loses X and Y.
        SUBROUTINE
Smudge  txa
        clc
        adc #G_EXT
        tax
        jsr Rd0
        ora #$80
        jmp Wr0

; Roll: the next byte from the dice (Dice.byte): eight turns of a 16-bit
; shift register. Keeps Y.
        SUBROUTINE
Roll    ldx #8
.turn   lsr DICE+1
        ror DICE
        bcc .no
        lda DICE+1
        eor #$B4
        sta DICE+1
.no     dex
        bne .turn
        lda DICE
        rts

; 1. The month begins.
        SUBROUTINE
Seed    TIME_LEFT 26
        bcc .out
        inc MONTH
        jsr FloodSeed
        inc MS
        sec
.out    rts

; 2. The flood, a lot a go.
        SUBROUTINE
Flood   TIME_LEFT 7
        bcc .out
        jsr FloodStep
        bcs Flood
        inc MS
        lda #0
        sta MI
        ldx #A_CUT+4
.z      sta ACC,x
        dex
        bpl .z
        sec
.out    rts

; 3. Cut off or not, and the counts. Game.trace_supply, and the sums of
; Game.pass_month's step 1 and Game.shop_pay.
        SUBROUTINE
Money   TIME_LEFT 7
        bcs .go
        rts
.go     ldx MI
        jsr Rd0
        sta TMP                 ; as it was
        and #$30
        bne .owned
        jmp .next
.owned  ldy #0
        cmp #$20
        bne .first
        ldy #4
.first  sty TMPX                ; whose counts
        lda TMP
        and #$3F
        bit TMP
        bmi .joined
        ora #$40
.joined sta SV
        cmp TMP
        beq .same
        ldx MI
        jsr Wr0
        lda SV
        eor TMP
        and #$40
        beq .same
        ldx MI                  ; newly cut off, or joined again: it looks different
        jsr Smudge
.same   ldy TMPX
        bit SV
        bvc .supp
        ldx ACC+A_CUT,y
        inx
        stx ACC+A_CUT,y
.supp   lda SV
        and #$03
        beq .next               ; not built on
        ldx ACC+A_BUILT,y
        inx
        stx ACC+A_BUILT,y
        bit SV
        bvs .next               ; cut off: it pays nothing
        lda SV
        and #$0C
        bne .nhouse
        ldx ACC+A_HOUSES,y
        inx
        stx ACC+A_HOUSES,y
.nhouse cmp #$04
        bne .nshop
        ldx ACC+A_SHOPS,y
        inx
        stx ACC+A_SHOPS,y
.nshop  cmp #$0C
        bne .nhall
        lda ACC+A_INCOME,y
        clc
        adc #R_HALL_INCOME
        sta ACC+A_INCOME,y
.nhall  lda MI                  ; anything built on a crossroads
        clc
        adc #G_LAND
        tax
        jsr Rd0
        and #$03
        cmp #3
        bne .next
        ldy TMPX
        lda ACC+A_INCOME,y
        clc
        adc #R_PRIZE_MONEY
        sta ACC+A_INCOME,y
.next   inc MI
        lda MI
        cmp #NLOTS
        bcs .done
        jmp Money
.done   inc MS
        sec
        rts

; 4. Each town's money. In: the halls and the crossroads, and $1 a shop:
; at most 4 shops, and one for every 3 houses. Out: $1 for every 4 built
; lots over 12. A town that cannot pay is left with nothing, and is short.
        SUBROUTINE
Pay     lda SHORT               ; (the settings share the byte)
        and #$E0
        sta SHORT
        ldx #1
        ldy #4
.town   lda ACC+A_SHOPS,y
        cmp #R_SHOP_MOST
        bcc .few
        lda #R_SHOP_MOST
.few    sta TMP                 ; shops that may pay
.cust   ldx TMP
        lda Threes,x
        cmp ACC+A_HOUSES,y
        beq .paid
        bcc .paid
        dec TMP                 ; not enough houses for so many
        bpl .cust
.paid   ldx #0
        cpy #4
        bne .who
        inx
.who    lda MONEY,x
        clc
        adc ACC+A_INCOME,y
        adc TMP
        sta TMPX                ; before the town pays for its size
        lda ACC+A_BUILT,y
        sec
        sbc #TOWN_FREE
        bcc .none
        bit OPT                 ; game B: a town may be bigger before it pays
        bvc .over
        sbc #TOWN_FREE_B-TOWN_FREE
        bcs .over
.none   lda #0
.over   lsr
        lsr
        sta TMP
        lda TMPX
        sec
        sbc TMP
        bcs .can
        lda ShortBit,x
        ora SHORT
        sta SHORT
        lda #0
.can    cmp #R_MAX_MONEY
        bcc .keep
        lda #R_MAX_MONEY
.keep   sta MONEY,x
        sty TMPX                ; for the report: a month with all it may have,
        cmp #R_MAX_MONEY
        bne .nfull
        txa
        clc
        adc #S_FULL
        tax
        lda #1
        jsr .count
        txa
        sec
        sbc #S_FULL
        tax
.nfull  ldy TMPX                ; and its lots cut off
        lda ACC+A_CUT,y
        beq .ncut
        pha
        txa
        clc
        adc #S_CUT
        tax
        pla
        jsr .count
.ncut   ldy TMPX
        tya
        beq .done
        ldy #0
        jmp .town
.done   inc MS
        lda #0
        sta MI
        sec
        rts
.count  sta TMP                 ; A more on byte X of what is kept, 255 at most
        ldy #RAM_S
        jsr RdB
        clc
        adc TMP
        bcc .c
        lda #255
.c      ldy #RAM_S
        jmp WrB
Threes  .byte 0, 3, 6, 9, 12
ShortBit .byte 1, 2

; 5. Growth, lot by lot in order, each asking the dice. Game.pass_month's
; step 2, and the works of a short town from its step 1.
        SUBROUTINE
Grow    TIME_LEFT 10
        bcc .out
        ldx MI
        jsr Rd0
        sta SV
        and #$30
        beq .next
        lsr
        lsr
        lsr
        lsr
        sta TMP                 ; 1 or 2: the town, and its bit in SHORT
        and SHORT
        beq .grows
        lda SV                  ; short: its works drop a size, and nothing of its grows
        and #$0C
        cmp #$08
        bne .next
        lda SV
        and #$03
        beq .next
        dec SV
        bne .store              ; always: its kind's bits are set
.grows  lda SV
        and #$03
        cmp #$03
        beq .next
        bit SV
        bvs .next               ; cut off
        tay                     ; its size
        lda PEOPLE              ; the town with fewer people grows twice as fast
        cmp PEOPLE+1
        beq .plain
        lda #1
        bcc .fewer
        lda #2
.fewer  cmp TMP
        bne .plain
        iny
        iny
        iny
.plain  sty TMPX
        jsr Roll
        ldy TMPX
        cpy #3                  ; a marked lot of the town with fewer: always built on
        beq .up
        cmp Chance,y
        bcs .next
.up     inc SV
.store  lda SV
        ldx MI
        jsr Wr0
        jsr Smudge
.next   inc MI
        lda MI
        cmp #NLOTS
        bcc Grow
        inc MS
        lda #0
        sta MI
        sec
.out    rts
; out of 256: a marked lot is built on, a building grows; then the same doubled
Chance  .byte R_BUILD_CHANCE, R_GROW_CHANCE, R_GROW_CHANCE, 0, R_GROW_CHANCE*2, R_GROW_CHANCE*2

; 6. The border. Game.strengths: a lot's defence is its own weight and
; its town's lots' round it; the attack is the rival's lots' round it. A
; lot falls if the attack is the greater.
        SUBROUTINE
Border  TIME_LEFT 13            ; time to look round the lot
        bcs .go
        rts
.skip   jmp .next
.go     ldx MI
        jsr Rd0
        and #$7F
        sta SV
        and #$30
        beq .skip
        sta ML                  ; its town
        eor #$30
        sta MK                  ; and the rival
        lda MI
        clc
        adc #G_EXT
        tax
        jsr Rd0
        sta LD
        and #$03
        bne .skip               ; taken not long ago: it cannot change hands yet
        ldx MI
        jsr Ring
        lda #0
        ldy #7
.any    ora pbuf,y
        dey
        bpl .any
        and MK
        beq .skip               ; no rival lot touches it
        TIME_LEFT 19            ; time to weigh it up. If not, this lot again next time
        bcs .weigh8
        rts
.weigh8 lda #0
        sta ATT
        sta MF                  ; defending
        lda LD
        sta TMPX
        lda SV
        jsr Weight
        sta DEF
        lda SV
        and #$0C
        cmp #$0C
        bne .round
        lda SV                  ; a hall is guarded: 3 more for each size
        and #$03
        tax
        lda DEF
        clc
        adc Guard,x
        sta DEF
.round  ldy #7
.lot    lda pbuf,y
        and #$30
        beq .nlot
        cmp ML
        bne .rival
        lda #0
        sta MF
        jsr .weigh
        clc
        adc DEF
        sta DEF
        bne .nlot
        beq .nlot
.rival  lda #$80
        sta MF
        jsr .weigh
        sta TMP
        lda SV                  ; the ring: a kind counts double against the kind it beats,
        and #$03                ; if that one is built
        beq .add
        lda SV
        lsr
        lsr
        and #$03
        tax
        lda pbuf,y
        and #$0C
        cmp BeatenBy,x
        bne .add
        asl TMP
.add    lda TMP
        clc
        adc ATT
        sta ATT
.nlot   dey
        bpl .lot
        lda DEF
        cmp ATT
        bcs .next
        lda SV                  ; it falls, and is heard
        and #$0C
        cmp #$0C
        bne .lsnd
        lda #SND_HALL
        bne .ssnd
.lsnd   lda SND
        cmp #$C0
        bcs .nsnd               ; (a hall falling is not cut short)
        lda #SND_CLASH
        bit OPT
        bmi .ssnd
        lda SV
        and #$30
        cmp #$20
        beq .gain
        lda #SND_LOSS
        bne .ssnd
.gain   lda #SND_GAIN
.ssnd   sta SND
.nsnd   lda SV                  ; and counted, for the report card: a lot the other town took
        and #$30
        cmp #$20
        ldx #0
        bcs .took               ; the east's lot: the west took it
        inx
.took   ldy #RAM_S
        jsr RdB
        clc
        adc #1
        ldy #RAM_S
        jsr WrB
        lda SV
        ora #$80
        ldx MI
        jsr Wr0
.next   inc MI
        lda MI
        cmp #NLOTS
        bcs .done
        jmp Border
.done   inc MS
        lda #0
        sta MI
        sta PEOPLE
        sta PEOPLE+1
        sec
        rts
.weigh  lda pbuf+8,y
        sta TMPX
        lda pbuf,y
; Weight: what the lot in A, its second byte in TMPX, adds to strength
; round about it. MF is 0 for defence, $80 for attack. Keeps Y.
; Game.weight: nothing if it is not built on or is cut off. A hall, its size
; and 1. Anything else its size, 2 more while rallied, and works 2 more in
; attack.
Weight  sta TMP
        and #$40
        bne .zero
        lda TMP
        and #$03
        beq .zero
        tax
        lda TMP
        and #$0C
        cmp #$0C
        bne .flat
        inx
        txa
        rts
.flat   cmp #$08
        bne .rally
        bit MF
        bpl .rally
        inx
        inx
.rally  lda TMPX
        and #$0C
        beq .is
        inx
        inx
.is     txa
        rts
.zero   lda #0
        rts
Guard   .byte 0, R_HALL_GUARD, R_HALL_GUARD*2, R_HALL_GUARD*3
BeatenBy .byte $08, $00, $04, $FF       ; works beat houses, houses beat shops, shops beat works

; 7. The lots that fell change hands, bare; a hall that fell is pulled
; down. Months of safety and of rally run down. The people are counted:
; a house holds as many as its size, and a crossroads built on counts 4.
        SUBROUTINE
Apply   TIME_LEFT 9
        bcs .go
        rts
.go     ldx MI
        jsr Rd0
        sta SV
        lda MI
        clc
        adc #G_EXT
        tax
        jsr Rd0
        sta LD
        and #$03
        beq .cool
        dec LD
.cool   lda LD
        and #$0C
        beq .ral
        lda LD
        sec
        sbc #$04
        sta LD
.ral    bit SV
        bpl .keep
        lda LD                  ; fallen: no rally, safe for 3 months, and to be drawn
        and #$70
        ora #$80 + R_COOL
        sta LD
        lda SV
        and #$0C
        cmp #$0C
        bne .nhall
        lda SV                  ; a hall: its town has one fewer, and the lot is a bare house's
        and #$30
        lsr
        lsr
        lsr
        lsr
        tay
        ldx HALLS-1,y
        dex
        stx HALLS-1,y
        lda SV
        and #$70
        bne .flip
.nhall  lda SV
        and #$7C
.flip   eor #$30
        sta SV
        ldx MI
        jsr Wr0
.keep   lda MI
        clc
        adc #G_EXT
        tax
        lda LD
        jsr Wr0
        lda SV
        and #$03
        beq .next
        sta TMP
        lda SV
        and #$30
        beq .next
        ldy #0
        cmp #$20
        bne .who
        iny
.who    sty TMPX
        lda SV
        and #$0C
        bne .nhouse
        lda PEOPLE,y
        clc
        adc TMP
        sta PEOPLE,y
.nhouse lda MI
        clc
        adc #G_LAND
        tax
        jsr Rd0
        and #$03
        cmp #3
        bne .next
        ldy TMPX
        lda PEOPLE,y
        clc
        adc #R_PRIZE_PEOPLE
        sta PEOPLE,y
.next   inc MI
        lda MI
        cmp #NLOTS
        bcs .done
        jmp Apply
.done   inc MS
        sec
        rts

; 8. A town that has conceded has lost. A town with no hall left has lost; if both, or if the time is up, the
; town with more people has won. GS: 3 the first town, 4 the second, 5 a draw.
        SUBROUTINE
End     TIME_LEFT 24            ; time for the marks that waited, too
        bcs .go
        rts
.go     lda #0
        sta MS
        sta HUDN
        sta DP
        ldx MONTH
        lda TimeBlocks,x
        sta TBAR
        ldx #S_GAVE             ; a town that conceded has lost, whatever else there is
        ldy #RAM_S
        jsr RdB
        sta TMP
        lda #5
        sec
        sbc TMP                 ; 4 if it was the first, 3 the second
        cmp #5
        beq .fair
        jmp .over
.fair   ldx MONTH
        lda HALLS
        beq .gone0
        lda HALLS+1
        bne .clock
        lda #3
        bne .over
.gone0  lda HALLS+1
        beq .count
        lda #4
        bne .over
.clock  cpx #MONTHS
        bcc .out
.count  lda PEOPLE
        cmp PEOPLE+1
        beq .draw
        lda #3
        bcs .over
        lda #4
        bne .over
.draw   lda #5
.over   sta GS
        lda #0                  ; the words that say so are still to draw; and before them,
        bit SETS                ; if there was fog, every lot again (PlayWork)
        bpl .nofog
        lda #256-NLOTS
.nofog  sta MI
        lda #20                 ; the bar across the top, whole: PlaySwitches gives it the winner's colour
        sta TBAR
        lda #SND_WON            ; and a few notes: up, or down if the computer won
        ldx GS
        cpx #4
        bne .fan
        bit OPT
        bmi .fan
        lda #SND_LOST
.fan    sta SND
        lda #0                  ; (the report card's count has not begun, nor the game shown again)
        sta COST
        sta PJ1
.out    sec
        rts
