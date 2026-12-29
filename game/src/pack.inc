; The report of the game, in slice SL_PACK, for code.inc: tools/report.py says
; what it holds, and makes the same one in Python (write, pack).
;
; What the game kept (sound.inc) is gathered first, and each kept board is
; looked through for who held the crossroads and how many halls there were.
; Then the report is written, a bit after another, five to a letter. If that
; is too many letters it is begun again with more left out.
        SUBROUTINE
PackWork
        ldx QST
        lda INTIM
        bmi .out
        cpx #QS_TEXT
        bcs .hop
        ldx PST
        cmp PkNeed,x
        bcc .out
        jsr .do
        lda PST
        cmp #PS_HEAD
        bcc PackWork
        lda PN                  ; too long: again, with more left out
        cmp #PK_MOST
        bcc PackWork
        inc PTRY
        lda #PS_TRY
        sta PST
        bne PackWork
.hop    lda #SL_MESS
        jmp PkHop
.out    rts
.do     lda PkHi,x
        pha
        lda PkLo,x
        pha
        rts
PS_TRY  = 5
PS_HEAD = 6
; The timer ticks for a piece of each kind: tests/test_report.py measures them.
PkNeed  .byte 30, 24, 24, 14, 24, 8, 12, 32, 26, 43, 26, 26, 16, 22, 10
PkLo    .byte <(PkInit-1), <(PkInit2-1), <(PkSamp-1), <(PkRoads-1), <(PkHold-1), <(PkTry-1), <(PkHead-1), <(PkPeople-1), <(PkFights-1)
        .byte <(PkChange-1), <(PkWhole-1), <(PkWhole-1), <(PkCount-1), <(PkSpots-1), <(PkEnd-1)
PkHi    .byte >(PkInit-1), >(PkInit2-1), >(PkSamp-1), >(PkRoads-1), >(PkHold-1), >(PkTry-1), >(PkHead-1), >(PkPeople-1), >(PkFights-1)
        .byte >(PkChange-1), >(PkWhole-1), >(PkWhole-1), >(PkCount-1), >(PkSpots-1), >(PkEnd-1)

; ---------------------------------------------------------------- what was kept
; PkS: rp on byte A of the page at X, for PkRd and PkWr. They keep Y.
PkS     sta rp
        stx rp+1
        rts
PkRd    ldx #RAM_S
        jmp RamRd
PkWr    ldx #RAM_S
        jmp RamWr
PkKept  ldy #RAM_S              ; A = byte X of the first page. Keeps X
        jmp RdB

; PkNum: A is the next of the report's first numbers. PkKNum: byte X of what is kept is.
PkKNum  jsr PkKept
PkNum   ldy PN
        inc PN
        jmp PkWr

; The first numbers, in the order of report.py's list. PkHead has their bits.
        SUBROUTINE
PkInit  lda #<SP_HEAD
        ldx #>SP_HEAD
        jsr PkS
        lda #0
        sta PN
        sta PTRY
        lda #PK_EDITION
        jsr PkNum
        jsr PkNum               ; (what is left out: PkTry puts it here)
        lda LANDN
        jsr PkNum
        lda OPT
        asl
        lda #0
        rol
        jsr PkNum               ; two players?
        lda OPT
        and #$03
        jsr PkNum               ; the rival
        lda #0
        bit OPT
        bvc .lean
        lda #1
.lean   jsr PkNum               ; boom years?
        lda #0
        bit OPT
        bmi .clear              ; (there is no fog with two)
        bit SETS
        bpl .clear
        lda #1
.clear  jsr PkNum
        ldx #S_GAVE
        jsr PkKNum              ; who conceded
        lda MONTH
        jsr PkNum
        ldx #S_LEADS
        jsr PkKept
        cmp #64
        bcc .few
        lda #63
.few    jsr PkNum
        ldx #S_TMON
        jsr PkKNum
        ldx #S_FLIP
        jsr PkKept
        cmp #1
        lda #0
        rol
        jsr PkNum               ; 1: the lead changed hands then
        ldx #S_LAST
        jsr PkKept
        asl
        lda #0
        rol
        jsr PkNum               ; and which town led after it
        inc PST
        rts

        SUBROUTINE
PkInit2 ldx #S_FULL
        jsr PkKNum
        ldx #S_FULL+1
        jsr PkKNum
        ldx #S_CUT
        jsr .cut
        ldx #S_CUT+1
        jsr .cut
        ldx #S_MARKS
        jsr PkKNum
        ldx #S_MARKS+1
        jsr PkKNum
        ldx #S_KEPT
        jsr .odd
        ldx #S_KEPT+1
        jsr .odd
        inc PST
        rts
.cut    jsr PkKept
        cmp #128
        bcc .c
        lda #127
.c      jmp PkNum
.odd    jsr PkKept
        and #1
        jmp PkNum

; The first sample is the land as the game began, and the last the end.
        SUBROUTINE
PkSamp  lda MONTH
        clc
        adc #4
        jsr PkDiv5
        sta PSN
        ldx #S_TMON
        jsr PkKept
        clc
        adc #4
        jsr PkDiv5
        cmp PSN
        bcc .in
        lda PSN
.in     sta PTN
        ldx #>SP_PEO
        lda #<SP_PEO
        jsr .none
        ldx #S_KEPT
        jsr .last
        ldx #>SP_TOOK
        lda #<SP_TOOK
        jsr .none
        ldx #S_TAKEN
        jsr .last
        lda #0
        sta PI
        sta PN                  ; how many crossroads were found
        inc PST
        rts
.none   jsr PkS
        ldy #0
        tya
        jsr PkWr
        iny
        lda #0
        jmp PkWr
.last   stx PT
        jsr PkKept
        pha
        lda PSN
        asl
        tay
        pla
        jsr PkWr
        iny
        sty PY
        ldx PT
        inx
        jsr PkKept
        ldy PY
        jmp PkWr
PkDiv5  ldy #0
.five   cmp #5
        bcc .rem
        sbc #5
        iny
        bne .five
.rem    tya
        rts

; The three crossroads' lots, ten lots a piece.
        SUBROUTINE
PkRoads lda PI
        clc
        adc #G_LAND
        tax
        ldy #RAM_G
        jsr RdB
        and #$03
        cmp #$03
        bne .next
        ldy PN
        cpy #3
        bcs .next
        lda PI
        sta PROAD,y
        inc PN
.next   inc PI
        lda PI
        cmp #NLOTS
        bcs .done
        lda INTIM
        bmi .out
        cmp #3
        bcs PkRoads
.out    rts
.done   inc PST                 ; the boards: the first is the land as it began
        lda #<SP_HOLD
        ldx #>SP_HOLD
        jsr PkS
        ldy #0
        tya
        jsr PkWr
        ldy #SP_HALL-SP_HOLD
        lda #5                  ; a hall each
        jsr PkWr
        lda #0
        sta PI
        sta PT
        lda #1
        sta PJ
        ldx #S_ROOM             ; no boards were kept: the shortest report
        jsr PkKept
        cmp #1
        beq .kept
        lda #5
        sta PTRY
        lda #PS_TRY
        sta PST
.kept   rts

; PkBoard: PBK and POF on the board of sample A. PkLot: A = its lot A.
        SUBROUTINE
PkBoard cmp PSN
        bcs .end                ; the last is the game as it ended
        ldy #SNAP_BANK          ; three boards to a bank
.third  cmp #3
        bcc .where
        sbc #3
        iny
        bne .third
.where  tax
        lda PkEighty,x
        jmp .is
.end    ldy #RAM_G
        lda #0
.is     sty PBK
        sta POF
        rts
PkEighty .byte 0, 80, 160
PkLot   clc
        adc POF
        tax
        ldy PBK
        jmp RdB

; Each kept board: the halls, lots by the piece, then who holds the crossroads.
; PJ is the sample, PI the lot, PT the halls so far.
        SUBROUTINE
PkHold  lda PJ
        jsr PkBoard
.lot    lda PI
        jsr PkLot
        tax
        and #$0C
        cmp #$0C
        bne .next
        txa
        and #$30
        beq .next
        ldy #1
        cmp #$10
        beq .one
        ldy #4
.one    tya
        clc
        adc PT
        sta PT
.next   inc PI
        lda PI
        cmp #NLOTS
        bcs .roads
        lda INTIM
        bmi .out
        cmp #14                 ; time for the roads, if this is the last
        bcs .lot
.out    rts
.roads  lda #0
        sta PLK
        ldy #2
.r      sty PY
        lda PROAD,y
        jsr PkLot
        tax
        and #$03
        beq .bare               ; nothing stands on it
        txa
        lsr
        lsr
        lsr
        lsr
        and #$03
.bare   asl PLK
        asl PLK
        ora PLK
        sta PLK
        ldy PY
        dey
        bpl .r
        lda #<SP_HOLD
        ldx #>SP_HOLD
        jsr PkS
        ldy PJ
        lda PLK
        jsr PkWr
        lda PJ
        clc
        adc #SP_HALL-SP_HOLD
        tay
        lda PT
        jsr PkWr
        lda #0
        sta PI
        sta PT
        lda PJ
        inc PJ
        cmp PSN
        bcc .out
        inc PST
        rts

; ---------------------------------------------------------------- the bits
; PutB: Y bits, from the top of A. Loses A, X and Y.
        SUBROUTINE
PutB    sta PV
.bit    asl PV
        rol PACC
        dec PNB
        bne .on
        sty PY
        lda PN
        cmp #PK_MOST            ; (more than there is room for: PackWork sees it)
        bcs .full
        lda #<SP_LET
        ldx #>SP_LET
        jsr PkS
        ldy PN
        lda PACC
        jsr PkWr
        inc PN
.full   lda PCHK                ; the check: five times what it was, and these
        asl
        asl
        clc
        adc PCHK
        clc
        adc PACC
        and #$1F
        sta PCHK
        lda #0
        sta PACC
        lda #5
        sta PNB
        ldy PY
.on     dey
        bne .bit
        rts

        SUBROUTINE
PkTry   ldx PTRY
        lda PkLeave,x
        sta PLEFT
        lda #<SP_HEAD
        ldx #>SP_HEAD
        jsr PkS
        ldy #1
        lda PLEFT
        jsr PkWr
        lda #0
        sta PN
        sta PACC
        sta PCHK
        sta PI
        lda #5
        sta PNB
        inc PST
        rts

; The first numbers, one a piece.
        SUBROUTINE
PkHead  lda #<SP_HEAD
        ldx #>SP_HEAD
        jsr PkS
        ldy PI
        jsr PkRd
        ldx PI
        ldy PkBits,x
        cpy #8
        beq .put
        pha
        tya
        tax
        pla
.up     asl                     ; to the top
        inx
        cpx #8
        bne .up
.put    jsr PutB
        inc PI
        lda PI
        cmp #21
        bcc .out
        lda #0
        sta PJ
        inc PST
        lda PLEFT
        and #LO_REST
        beq .out
        lda #PS_LAST
        sta PST
        lda #0
        sta PI
        lda PSN
        jsr PkBoard
        lda #$80
        sta PF
.out    rts
PkBits  .byte 3, 5, 8, 1, 2, 1, 1, 2, 8, 6, 8, 1, 1, 8, 8, 7, 7, 8, 8, 1, 1
PS_LAST = 10

; PkTwo: the sample after PJ, two on or the last, to PI. PkOne: one on, if every one is sent.
        SUBROUTINE
PkOne   lda PLEFT
        and #LO_TENS
        bne PkTwo
        ldx PJ
        inx
        bne .is
PkTwo   ldx PJ
        inx
        cpx PSN
        bcs .is
        inx
.is     stx PI
        rts
; PkGap: A = the byte for town X at sample PI less that at sample PJ, in the table rp is on.
; PkHalf: each halved first.
        SUBROUTINE
PkGap   lda #0
        beq .go
PkHalf  lda #1
.go     sta PO
        stx PT
        lda PJ
        jsr .at
        sta PV
        lda PI
        jsr .at
        sec
        sbc PV
        rts
.at     asl
        ora PT
        tay
        jsr PkRd
        ldx PO
        beq .all
        lsr
.all    rts

; Each town's change in people, in twos: a sample a piece.
        SUBROUTINE
PkPeople
        jsr PkOne
        ldx #0
        jsr .town
        ldx #1
        jsr .town
        lda PI
        sta PJ
        cmp PSN
        bcc .out
        lda #0
        sta PJ
        inc PST
.out    rts
.town   lda #<SP_PEO
        ldy #>SP_PEO
        sta rp
        sty rp+1
        jsr PkHalf
        tax
        beq .none
        bmi .fewer
        cmp #5
        bcc .four
        cmp #9
        bcc .eight
        cmp #17
        bcs .any
        dex                     ; 11110 and three bits:
        txa                     ; the change less one is 8 to 15, and its low three
        and #7
        ora #$F0
        ldy #8
        jmp PutB
.none   ldy #1
        jmp PutB                ; 0
.four   dex                     ; 10 and two bits
        txa
        asl
        asl
        asl
        asl
        ora #$80
        ldy #4
        jmp PutB
.eight  txa                     ; 110 and two bits
        sec
        sbc #5
        asl
        asl
        asl
        ora #$C0
        ldy #5
        jmp PutB
.fewer  cmp #256-8
        bcc .any
        eor #$FF                ; 1110 and three bits: how many fewer, less one
        asl
        ora #$E0
        ldy #7
        jmp PutB
.any    txa                     ; 11111 and all of it
        pha
        lda #$F8
        ldy #5
        jsr PutB
        pla
        ldy #8
        jmp PutB

; The lots each town took from the other, over ten months.
        SUBROUTINE
PkFights
        jsr PkTwo
        ldx #0
        jsr .town
        ldx #1
        jsr .town
        lda PI
        sta PJ
        cmp PSN
        bcc .out
        lda #1
        sta PJ
        inc PST
.out    rts
.town   lda #<SP_TOOK
        ldy #>SP_TOOK
        sta rp
        sty rp+1
        jsr PkGap
        cmp #2
        bcs .two
        tax
        beq .none
        lda #$80                ; 10
        ldy #2
        jmp PutB
.none   ldy #1                  ; 0
        jmp PutB
.two    cmp #4
        bcs .four
        and #1                  ; 110 and a bit
        asl
        asl
        asl
        asl
        ora #$C0
        ldy #4
        jmp PutB
.four   cmp #8
        bcs .many
        and #3                  ; 1110 and two
        asl
        asl
        ora #$E0
        ldy #6
        jmp PutB
.many   sbc #8                  ; 1111 and five (carry is set)
        cmp #32
        bcc .m
        lda #31
.m      pha
        lda #$F0
        ldy #4
        jsr PutB
        pla
        asl
        asl
        asl
        ldy #5
        jmp PutB

; What changed: PJ is the sample. The crossroads in turn, then the halls.
        SUBROUTINE
PkChange
        lda #<SP_HOLD
        ldx #>SP_HOLD
        jsr PkS
        ldy PJ
        jsr PkRd
        sta PLFT                ; as they are,
        dey
        jsr PkRd
        sta PUP                 ;   and as they were
        lda #0
        sta PT
.road   lda PLFT
        and #$03
        sta PO
        lda PUP
        and #$03
        cmp PO
        beq .same
        tax
        lda PT                  ; 1, which, and whose: a 1 if it is the later of the two it was not
        asl
        asl
        asl
        asl
        asl
        ora #$80
        ldy PO
        jsr PkOther
        bcc .low
        ora #$10
.low    ldy #4
        jsr PutB
.same   lsr PLFT
        lsr PLFT
        lsr PUP
        lsr PUP
        inc PT
        lda PT
        cmp #3
        bcc .road
        lda #<SP_HALL
        ldx #>SP_HALL
        jsr PkS
        ldy PJ
        jsr PkRd
        sta PLFT
        dey
        jsr PkRd
        sta PUP
        lda #$E0                ; 111, the town, and 1 for one more
        jsr .halls
        lsr PLFT
        lsr PLFT
        lsr PUP
        lsr PUP
        lda #$F0
        jsr .halls
        lda #0
        ldy #1
        jsr PutB
        lda PJ
        inc PJ
        cmp PSN
        bcc .out
        lda #0
        sta PI
        inc PST                 ; PS_LAST: the last board, in full
        lda PSN
        jsr PkBoard
        ldx #$C0
        lda PLEFT
        and #LO_SIZES
        beq .sizes
        ldx #$80
.sizes  stx PF
.out    rts
.halls  sta PLOT
.h      lda PUP
        and #$03
        sta PO
        lda PLFT
        and #$03
        cmp PO
        beq .out
        bcs .more
        dec PUP
        lda PLOT
        jmp .put
.more   inc PUP
        lda PLOT
        ora #$08
.put    ldy #5
        jsr PutB
        jmp .h

; PkOther: carry set if Y, 0 to 2 and not X, is the later of the two that X is not. Keeps A.
        SUBROUTINE
PkOther cpx #2
        beq .two
        cpy #2                  ; X is 0 or 1: the later is 2
        rts
.two    cpy #1                  ; X is 2: the later is 1
        rts

; ---------------------------------------------------------------- a board
; PkWhole: lot PI of the board at PBK and POF. Whose it is, and by PF its kind
; and its size. After the last board comes the one at the turn, by this too.
        SUBROUTINE
PkWhole lda PI
        clc
        adc #G_LAND
        tax
        ldy #RAM_G
        jsr RdB
        sta PLAND
        and #$03
        cmp #WATER
        bne .dry
        jmp .next
.dry    lda PI
        jsr PkLot
        sta PLOT
        lda #0
        sta PLFT
        sta PUP
        bit PLAND
        bvs .edge
        lda PI
        sec
        sbc #1
        jsr PkLot
        sta PLFT
.edge   lda PI
        cmp #10
        bcc .top
        sbc #10
        jsr PkLot
        sta PUP
.top    lda PLOT
        jsr PkOwner
        sta PO
        lda PLFT                ; as the lot to the left, or if that is nobody's the one above
        jsr PkOwner
        bne .like
        lda PUP
        jsr PkOwner
.like   tax
        ldy PO
        cpx PO
        bne .other
        lda #0
        ldy #1
        bne .whose
.other  lda #$80
        jsr PkOther
        bcc .low
        ora #$40
.low    ldy #2
.whose  jsr PutB
        lda PO
        beq .next
        bit PF
        bpl .next
        ldx #0                  ; its kind: as the last neighbour of the same town, or a house
        lda PLFT
        jsr PkOwner
        cmp PO
        bne .up
        lda PLFT
        jmp .near
.up     lda PUP
        jsr PkOwner
        cmp PO
        bne .house
        lda PUP
.near   lsr
        lsr
        and #$03
        tax
.house  stx PLK
        lda PLOT
        lsr
        lsr
        and #$03
        cmp PLK
        beq .same
        bcc .n
        sbc #1                  ; (carry is set) the other three in order: 10, 110, 111
.n      tax
        lda PkKind,x
        ldy PkKindN,x
        bne .kind
.same   lda #0
        ldy #1
.kind   jsr PutB
        bit PF
        bvc .next
        lda PLOT                ; its size: 0 full, or 1 and it
        and #$03
        cmp #$03
        beq .full
        lsr
        ror
        ror
        lsr
        ora #$80
        ldy #3
        bne .size
.full   lda #0
        ldy #1
.size   jsr PutB
.next   inc PI
        lda PI
        cmp #NLOTS
        bcc .out
        lda #0
        sta PI
        inc PST
        lda PST
        cmp #PS_LAST+1
        bne .count
        lda PLEFT
        and #LO_TURN
        bne .end
        lda PTN                 ; the board at the turn
        jsr PkBoard
        ldx #$80
        lda PLEFT
        and #LO_KINDS
        beq .kinds
        ldx #0
.kinds  stx PF
.out    rts
.end    lda #PS_END
        sta PST
        rts
.count  lda #0
        sta PT
        sta PJ
        jmp PkBefore
PS_END  = 14
PkKind  .byte $80, $C0, $E0
PkKindN .byte 2, 3, 3
PkOwner lsr
        lsr
        lsr
        lsr
        and #$03
        rts

; PkBefore: PBK2 and POF2 on the board two samples before the turn's. If that is
; the land as the game began, PBK2 is 0 and PHOME has the halls, from the ROM.
        SUBROUTINE
PkBefore
        ldx PBK
        ldy POF
        stx QM0
        sty QM1
        lda PTN
        sec
        sbc #2
        beq .began
        bcc .began
        jsr PkBoard
        lda PBK
        sta PBK2
        lda POF
        sta POF2
        lda QM0
        sta PBK
        lda QM1
        sta POF
        rts
.began  lda #0
        sta PBK2
        sta rp+1
        ldx LANDN               ; 85 lands to a slice, 24 bytes each
        dex
        txa
        ldy #SL_LANDS
.s      cmp #85
        bcc .in
        sbc #85
        iny
        bne .s
.in     sty PV
        sta PY
        asl                     ; times 3,
        rol rp+1
        clc
        adc PY
        bcc .c
        inc rp+1
.c      ldx #3                  ; times 8
.x8     asl
        rol rp+1
        dex
        bne .x8
        sta rp
        lda rp+1
        ora #$F0
        sta rp+1
        ldy #20
        ldx PV
        jsr RomRd
        sta PHOME
        iny
        ldx PV
        jsr RomRd
        sta PHOME+1
        rts

; PkSpot: lot PI of the board at the turn. A and Z: 0 nobody's. Carry set: it was the other town's before.
        SUBROUTINE
PkSpot  lda PI
        jsr PkLot
        jsr PkOwner
        sta PO
        beq .no
        lda PBK2
        bne .kept
        ldx #1                  ; the land as it began: only the halls were anybody's
        lda PI
        cmp PHOME
        beq .was
        inx
        cmp PHOME+1
        beq .was
        bne .own
.kept   lda PI
        clc
        adc POF2
        tax
        ldy PBK2
        jsr RdB
        jsr PkOwner
        beq .own
        tax
.was    cpx PO
        beq .own
        lda PO
        sec
        rts
.own    lda PO
.no     clc
        rts

; How many such lots, 15 at most.
        SUBROUTINE
PkCount jsr PkSpot
        bcc .next
        lda PT
        cmp #15
        bcs .next
        inc PT
.next   inc PI
        lda PI
        cmp #NLOTS
        bcs .done
        lda INTIM
        bmi .out
        cmp #14
        bcs PkCount
.out    rts
.done   lda PT
        asl
        asl
        asl
        asl
        ldy #4
        jsr PutB
        lda #0
        sta PI
        inc PST
        lda PT
        bne .out
        inc PST                 ; none: the end
        rts

; And the owned lots passed over before each: a lot a piece.
        SUBROUTINE
PkSpots jsr PkSpot
        beq .next
        bcs .spot
        inc PJ
.next   inc PI
        rts                     ; (the last is always found before the board ends)
.spot   lda PJ
        cmp #7
        bcc .few
        sbc #7                  ; 7 is seven, and go on: this lot again
        sta PJ
        lda #$E0
        ldy #3
        jmp PutB
.few    asl
        asl
        asl
        asl
        asl
        ldy #3
        jsr PutB
        lda #0
        sta PJ
        dec PT
        bne .next
        inc PST
        rts

; Noughts to the end of the letter, and the check.
        SUBROUTINE
PkEnd   lda PNB
        cmp #5
        beq .whole
        lda #0
        ldy #1
        jsr PutB
        jmp PkEnd
.whole  lda PN
        cmp #PK_MOST
        bcs .out                ; too long: PackWork begins again
        lda #<SP_LET
        ldx #>SP_LET
        jsr PkS
        ldy PN
        lda PCHK
        jsr PkWr
        ldx PN                  ; and the game's own letter
        inx
        inx
        stx PKLEN
        lda #0
        sta PN
        sta QI
        sta QK
        sta PKJ
        sta PKPH
        sta PKACC
        lda #8
        sta PKNB
        inc QST                 ; QS_TEXT
.out    rts

        PK_LEAVE_TABLE
        ECHO "slice", [SL_PACK]d, "the report:", [$F7F9 - *]d, "bytes free"
        ds [$F7F9 - *], $FF
PkHop   sta curslice            ; to slice A: the three slices of the code's screen have this at one address
        sta $3F
        jmp PackWork
