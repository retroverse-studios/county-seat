; The computer rival's choosing: CartRival.pick in ../model/cart_rival.py,
; which is Plan.score in ../model/rivals.py in whole numbers. It plays the
; second town. RivalStep is called through Far when nothing else wants the
; time, while AS is 1 or 2:
;   1  a look over the land: how many lots it has, how many shops, where
;      its halls and the other town's first hall are
;   2  every lot in turn, and for each what it could be marked for, scored.
;      The best score, with a little chance added, is its target
; Either starts again if a lot is marked or a month's sums are done before
; it ends, so a choice is always made on the land as it stands. After 2,
; AS is 3 if it has a target and 4 if there is nothing it wants.
;
; Its memory, in the game's RAM, since there is no room left elsewhere:
R_LEVEL = 240           ; 0 easy, 1 normal, 2 hard
R_FOE   = 241           ; the other town's first hall
R_PLAN  = 242           ; 0 spread, 1 hold, 2 bank
R_DICE  = 243           ; and 244: its own shift register
R_BEST  = 245           ; the best score so far, and what for
R_BLOT  = 246
R_BKIND = 247
R_TLOT  = 248           ; its target
R_TKIND = 249
R_MINE  = 250           ; lots it owns (during the look)
R_SHOPS = 251           ;   and shops
R_SHOPOK = 252          ; 1: it wants another shop
R_FIRED = 253           ; the lot it last marked, for the tests. $FF: none
R_H1    = 254           ; its own halls. $FF: none
R_H2    = 255
; RvIn (cart_fixed.inc) reads the first eight into the variables below in
; one go, and RvOut writes back the five that change.

; While a step runs:
V_MINE  = MW            ; the look's counts; in the scoring, the shift register
V_SHOPS = ME
V_FOE   = FREV
V_PLAN  = FHIGH         ; (the look keeps its first hall here)
V_LEVEL = PP            ; (and its second)
V_BEST  = ML
V_BLOT  = MK
V_BKIND = MF
V_NEAR  = COST          ; round the lot: empty land in the low four bits, its own lots in the high
V_FRONT = PL            ; bit 7: a lot of the other town touches it
V_BASE  = TMPX
V_KINDS = preg          ; and prow, pkeep: the other town's built houses, shops and works round it
V_ACC   = pcnt

        SUBROUTINE
RivalStep
        lda AS
        cmp #1
        beq Look
        jmp Scan

; RivalInit: a new game. Its shift register starts as Dice(land + 300),
; its plan goes by the land, and it is ready to choose.
        SUBROUTINE
RivalInit
        lda #1
        sta AS
        sta ATICK
        lda #0
        sta AI
        lda #2
        sta TMP
        lda LANDN
        asl
        bcc .a
        inc TMP
.a      clc
        adc #$59
        bcc .b
        inc TMP
.b      ldx #R_DICE
        jsr Wr0
        inx
        lda TMP
        jsr Wr0
        ldx #R_FIRED
        lda #$FF
        jsr Wr0
        lda LANDN
.m      cmp #3
        bcc .p
        sbc #3
        bcs .m
.p      ldx #R_PLAN
        jsr Wr0
        ldx #R_LEVEL
        lda OPT
        and #$03
        jmp Wr0

; 1. The look.
Look    TIME_LEFT 18
        bcs .go
        rts
.go     lda AI
        bne .load
        sta V_MINE
        sta V_SHOPS
        lda #$FF
        sta V_FOE
        sta V_PLAN
        sta V_LEVEL
        bne .lot
.load   ldx #R_MINE
        jsr Rd0
        sta V_MINE
        inx
        jsr Rd0
        sta V_SHOPS
        ldx #R_FOE
        jsr Rd0
        sta V_FOE
        ldx #R_H1
        jsr Rd0
        sta V_PLAN
        inx
        jsr Rd0
        sta V_LEVEL
.lot    TIME_LEFT 13
        bcs .one
        jmp .save
.one    ldx AI
        jsr Rd0
        sta SV
        and #$30
        beq .next
        cmp #$20
        bne .foe
        inc V_MINE
        lda SV
        and #$0C
        cmp #$04
        bne .nshop
        inc V_SHOPS
.nshop  cmp #$0C
        bne .next
        lda V_PLAN              ; a hall of its own
        cmp #$FF
        bne .second
        lda AI
        sta V_PLAN
        bpl .next
.second lda AI
        sta V_LEVEL
        bpl .next
.foe    lda SV
        and #$0C
        cmp #$0C
        bne .next
        lda V_FOE
        cmp #$FF
        bne .next
        lda AI
        sta V_FOE
.next   inc AI
        lda AI
        cmp #NLOTS
        bcc .lot
        ldx #R_PLAN             ; does it want another shop? One for every so many lots
        jsr Rd0
        tay
        lda LotsAShop,y
        sta TMP
        lda #0
        ldx V_SHOPS
        beq .cmp
.mul    clc
        adc TMP
        dex
        bne .mul
.cmp    cmp V_MINE
        lda #0
        bcs .want
        lda #1
.want   ldx #R_SHOPOK
        jsr Wr0
        lda #0
        sta AI
        ldx #R_BEST
        jsr Wr0
        inc AS
.save   ldx #R_MINE
        lda V_MINE
        jsr Wr0
        inx
        lda V_SHOPS
        jsr Wr0
        ldx #R_FOE
        lda V_FOE
        jsr Wr0
        ldx #R_H1
        lda V_PLAN
        jsr Wr0
        inx
        lda V_LEVEL
        jmp Wr0

; 2. The scoring.
        SUBROUTINE
Scan    TIME_LEFT 6
        bcs .go
        rts
.go     jsr RvIn
.lot    jsr ScoreLot
        bcc .save               ; out of time: this lot again next time
        inc AI
        lda AI
        cmp #NLOTS
        bcc .lot
        ldx #R_TLOT             ; the target, if anything scored
        lda V_BLOT
        jsr Wr0
        inx
        lda V_BKIND
        jsr Wr0
        lda #3
        ldx V_BEST
        bne .has
        lda #4
.has    sta AS
.save   jmp RvOut

; ScoreLot: lot AI, for each thing it may be marked for. Carry clear: there
; was not the time, and nothing was done.
        SUBROUTINE
ScoreLot
        TIME_LEFT 4
        bcs .go
.late   clc
        rts
.go     ldx AI
        bpl .whole
        jmp Second              ; a border lot of its own, half done
.whole  jsr Rd0
        sta SV
        and #$30
        cmp #$10
        beq .skip               ; the other town's
        lda AI
        clc
        adc #G_LAND
        tax
        jsr Rd0
        and #$03
        sta LD
        cmp #2
        beq .skip               ; water
        TIME_LEFT 20
        bcc .late
        ldx AI
        jsr Ring
        lda #0                  ; what is round it
        sta V_NEAR
        sta V_FRONT
        sta V_KINDS
        sta V_KINDS+1
        sta V_KINDS+2
        ldy #7
.f      lda pbuf,y
        and #$30
        beq .fn
        cmp #$10
        bne .mine
        lda #$80
        sta V_FRONT
        lda pbuf,y
        and #$03
        beq .fn
        lda pbuf,y
        lsr
        lsr
        and #$03
        tax
        cpx #3
        beq .fn
        inc V_KINDS,x
        bne .fn
.mine   lda V_NEAR
        clc
        adc #$10
        sta V_NEAR
.fn     dey
        bpl .f
        lda SV
        and #$30
        beq .fresh
        jmp Own
.skip   sec
        rts
.late2  clc
        rts
.fresh  TIME_LEFT 22
        bcc .late2
        ldx #3                  ; nobody's: it must touch a built house or hall of its own
.r      ldy Beside,x
        lda pbuf,y
        and #$30
        cmp #$20
        bne .rn
        lda pbuf,y
        and #$03
        beq .rn
        lda pbuf,y
        and #$0C
        beq .reach
        cmp #$0C
        beq .reach
.rn     dex
        bpl .r
        bmi .skip
.reach  lda #7                  ; the open land round it: nobody's, and not water
        sta V_ACC
.o      ldy V_ACC
        lda pbuf,y
        and #$30
        bne .on
        lda pbuf+8,y
        and #$20
        bne .on                 ; beyond the edge
        lda AI
        clc
        adc Step6,y
        clc
        adc #G_LAND
        tax
        jsr Rd0
        and #$03
        cmp #2
        beq .on
        inc V_NEAR
.on     dec V_ACC
        bpl .o
        ldx V_FOE               ; a house: the nearer the other hall and the more open land, the better
        ldy AI
        jsr Gap
        eor #$FF
        sec
        adc #10
        ldx V_PLAN
        clc
        adc HouseN,x
        sta V_BASE
        lda V_NEAR
        and #$0F
        clc
        adc V_BASE
        sta V_BASE
        ldx #0
        jsr .fkind
        lda #0                  ; a shop: behind the lines, if it wants one
        sta V_BASE
        bit V_FRONT
        bmi .s1
        ldx #R_SHOPOK
        jsr Rd0
        cmp #0
        beq .s1
        ldx V_PLAN
        lda ShopN,x
        sta V_BASE
.s1     ldx #1
        jsr .fkind
        lda #0                  ; works: where the towns meet
        sta V_BASE
        bit V_FRONT
        bpl .w1
        ldx V_PLAN
        lda WorksN,x
        sta V_BASE
.w1     ldx #2
        jsr .fkind
        sec
        rts
; kind X on fresh ground, wanted V_BASE: on the border, more for each lot of
; the other town it beats and less for each that beats it; a crossroads 10 more.
.fkind  bit V_FRONT
        bpl .prize
        ldy V_LEVEL
        lda Answer,y
        beq .prize
        jsr Edge
        sta TMP
        lda V_BASE
        bne .radd
        lda TMP
        bmi .prize
        beq .prize
.radd   ldy V_LEVEL
        lda Answer,y
        tay
        lda TMP
.rs     asl
        dey
        bne .rs
        clc
        adc V_BASE
        sta V_BASE
.prize  lda V_BASE
        bmi .cand
        beq .cand
        lda LD
        cmp #3
        bne .cand
        lda V_BASE
        clc
        adc #10
        sta V_BASE
.cand   txa
        tay
        lda V_BASE
        jmp Cand

; A lot of its own. One on the border is done in two halves, since
; weighing it up as works takes long: the second may wait for the next
; call, and bit 7 of AI says so.
        SUBROUTINE
Second  TIME_LEFT 39
        bcc .late
        txa
        and #$7F
        sta AI
        tax
        jsr Rd0
        sta SV
        lda AI
        clc
        adc #G_EXT
        tax
        jsr Rd0
        sta LD
        ldx AI
        jsr Ring
        lda #$80
        sta V_FRONT
        bne .works
Own     lda SV
        and #$0C
        cmp #$0C
        bne .nhall
.fin    sec                     ; a hall stays a hall
        rts
.nhall  TIME_LEFT 13
        bcs .ok
.late   clc
        rts
.ok     lda AI
        clc
        adc #G_EXT
        tax
        jsr Rd0
        sta LD
        ldx #0
        jsr .kind
        ldx #1
        jsr .kind
        bit V_FRONT
        bpl .third
        lda AI                  ; on the border: the second half, now if there is the time
        ora #$80
        sta AI
        TIME_LEFT 30
        bcc .late
        lda AI
        and #$7F
        sta AI
.works  lda #0                  ; (Weak counts the other town's kinds again)
        sta V_KINDS
        sta V_KINDS+1
        sta V_KINDS+2
        ldx #2
        jsr .kind
        jmp .fin
.third  ldx #2
        jsr .kind
        lda SV                  ; a second hall: on a full house, joined, away from the border,
        and #$4F                ; with the price and as much again in hand
        cmp #$03
        bne .fin
        lda HALLS+1
        cmp #2
        bcs .fin
        bit V_FRONT
        bmi .fin
        lda MONEY+1
        cmp #60
        bcc .fin
        ldx #R_H1
        jsr Rd0
        tax
        ldy AI
        jsr Gap
        sta V_BASE
        ldx #R_H2
        jsr Rd0
        cmp #$FF
        beq .far
        tax
        ldy AI
        jsr Gap
        cmp V_BASE
        bcs .far
        sta V_BASE
.far    lda V_BASE              ; the further from its halls the better, up to 6
        cmp #6
        bcc .six
        lda #6
.six    clc
        adc #30
        sta V_BASE
        lda V_NEAR              ; and with its own lots round it
        lsr
        lsr
        lsr
        lsr
        clc
        adc V_BASE
        ldy #3
        jsr Cand
        jmp .fin
.out    rts
; kind X on a lot of its own.
.kind   lda SV
        lsr
        lsr
        and #$03
        sta TMP
        cpx TMP
        bne .other
        bit SV                  ; the kind it is: a rally, on the border only, if it is built,
        bvs .out                ; joined, not rallied already, and there is 5 to spare
        lda SV
        and #$03
        beq .out
        lda LD
        and #$0C
        bne .out
        bit V_FRONT
        bpl .out
        lda MONEY+1
        sec
        sbc #5
        bcc .out
        cmp PriceR,x
        bcc .out
        lda SV
        and #$03
        eor #$FF
        sec
        adc #15                 ; 6, and 6 for the border, and 3 less its size
        cpx #0
        bne .rc
        clc
        adc #4                  ; a house holds people
.rc     stx TMP
        ldy TMP
        jmp Cand
.other  lda #0
        sta V_BASE
        cpx #2
        bne .rebuild
        bit V_FRONT             ; rebuilt as works: a border lot about to fall, or a border
        bpl .rebuild            ; house when it is rich
        jmp Weak                ; (a jump there and back: the stack has no room for a call)
WeakBack
        sta TMP
        ldx #2
        lda #0
        sta V_BASE
        ldy V_PLAN
        lda NerveN,y
        sec
        sbc TMP
        bmi .rich
        lda WorksN,y
        sec
        sbc #2
        sta V_BASE
        bne .rebuild
.rich   lda SV
        and #$0C
        bne .rebuild
        lda MONEY+1
        cmp RichN,y
        bcc .rebuild
        lda WorksN,y
        sec
        sbc #4
        sta V_BASE
.rebuild bit V_FRONT            ; rebuilt to answer the other town: if this kind beats 2 more
        bpl .cand               ; of its lots here than lose to them, and more than the kind
        ldy V_LEVEL             ; the lot is now, and there is 20 in hand
        lda Answer,y
        beq .cand
        lda MONEY+1
        cmp #20
        bcc .cand
        jsr Edge
        bmi .cand
        cmp #2
        bcc .cand
        sta V_ACC
        stx TMP
        lda SV
        lsr
        lsr
        and #$03
        tax
        jsr Edge
        ldx TMP
        sta TMP
        lda V_ACC
        sec
        sbc TMP
        bmi .cand
        beq .cand
        ldy V_LEVEL
        lda Answer,y
        tay
        lda V_ACC
.shift  asl
        dey
        bne .shift
        clc
        adc #8
        cmp V_BASE
        bcc .cand
        sta V_BASE
.cand   txa
        tay
        lda V_BASE
; Cand: score A for kind Y on lot AI. Nothing if it is 0 or less. It is
; capped at 55, times 4, plus a few bits from the shift register, turned
; once; the first best is kept.
        SUBROUTINE
Cand    cmp #0
        bmi .no
        beq .no
        cmp #56
        bcc .c
        lda #55
.c      asl
        asl
        sta TMP
        lsr V_SHOPS             ; one turn of the shift register
        ror V_MINE
        bcc .nt
        lda V_SHOPS
        eor #$B4
        sta V_SHOPS
.nt     lda V_MINE
        ldx V_LEVEL
        and RChance,x
        clc
        adc TMP
        cmp V_BEST
        bcc .no
        beq .no
        sta V_BEST
        lda AI
        sta V_BLOT
        sty V_BKIND
.no     rts

; Edge: built lots of the other town round this one that kind X beats, less
; those that beat it. Plan.edge. Keeps X.
        SUBROUTINE
Edge    ldy EBeat,x
        lda V_KINDS,y
        ldy EBy,x
        sec
        sbc V_KINDS,y
        rts
EBeat   .byte 1, 2, 0           ; houses beat shops, shops beat works, works beat houses
EBy     .byte 2, 0, 1
BeatenBy6 .byte $08, $00, $04, $FF

; Weak: this lot's defence less the attack on it. Game.strengths, as the
; border pass of the month's sums works it out (month.inc). It counts the
; other town's built kinds round the lot into V_KINDS as it goes. Loses X,
; Y, TMPX.
        SUBROUTINE
Weak    lda LD
        sta TMPX
        lda SV
        jsr Weigh
        sta V_ACC
        ldy #7
.w      lda pbuf,y
        and #$30
        beq .wn
        lda pbuf+8,y
        sta TMPX
        lda pbuf,y
        jsr Weigh
        sta TMP
        lda pbuf,y
        and #$30
        cmp #$20
        bne .foe
        lda V_ACC
        clc
        adc TMP
        sta V_ACC
        jmp .wn
.foe    lda pbuf,y
        and #$03
        beq .wn
        lda pbuf,y
        lsr
        lsr
        and #$03
        tax
        cpx #3
        beq .nk
        inc V_KINDS,x
.nk     lda TMP
        beq .wn
        lda pbuf,y
        and #$0C
        cmp #$08
        bne .ring
        inc TMP                 ; works count 2 more in attack
        inc TMP
.ring   lda SV
        and #$03
        beq .sub
        lda SV
        lsr
        lsr
        and #$03
        tax
        lda pbuf,y
        and #$0C
        cmp BeatenBy6,x
        bne .sub
        asl TMP                 ; and a kind counts double against the kind it beats
.sub    lda V_ACC
        sec
        sbc TMP
        sta V_ACC
.wn     dey
        bpl .w
        lda V_ACC
        jmp WeakBack
; Weigh: what the lot in A, its second byte in TMPX, adds to defence. Keeps Y.
Weigh   sta TMP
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
.flat   lda TMPX
        and #$0C
        beq .is
        inx
        inx
.is     txa
        rts
.zero   lda #0
        rts

; Gap: how far lot X is from lot Y, counting a corner step as one.
        SUBROUTINE
Gap     lda ColOf6,x
        sec
        sbc ColOf6,y
        bcs .c
        eor #$FF
        adc #1
.c      sta TMP
        lda RowOf6,x
        sec
        sbc RowOf6,y
        bcs .r
        eor #$FF
        adc #1
.r      cmp TMP
        bcs .out
        lda TMP
.out    rts

Step6   .byte 256-11, 256-10, 256-9, 256-1, 1, 9, 10, 11
Beside  .byte 1, 3, 4, 6                ; in what Ring gives: up, left, right, down
PriceR  .byte 3, 5, 8
; the three plans: spread, hold, bank
HouseN  .byte 12, 10, 9
ShopN   .byte 40, 40, 40
LotsAShop .byte 8, 5, 4
WorksN  .byte 6, 40, 16
NerveN  .byte 0, 1, 1
RichN   .byte 99, 40, 30
; the three levels: easy, normal, hard
RChance .byte $1F, $0F, $01             ; bits of chance in a score
Answer  .byte 0, 2, 3                   ; it answers your kinds: not at all, times 4, times 8
