; The game. The rules are ../model/game.py's; a routine here names the
; function there that it follows.
;
; The game's RAM is a bank of the cartridge's, read and written through Rd0
; and Wr0 in the fixed slice. For lot n, 0 to 79, left to right and top to
; bottom:
;   byte n       bits 0-1 its size, 0 marked and not built on, to 3
;                bits 2-3 its kind: 0 house, 1 shop, 2 works, 3 hall
;                bits 4-5 its owner: 0 nobody, 1 west, 2 east
;                bit 6    cut off from its hall
;   byte 80+n    bits 0-1 months it cannot be taken; bits 2-3 months rallied
;   byte 160+n   the land: 0 plain, 1 wood, 2 water, 3 a crossroads
;
; The picture is 768 bytes in another bank that ColKernel, in the fixed
; slice, reads line by line. LotDraw, in a slice of its own (draw.inc),
; writes one lot's share of them.

LOAD_TICKS      = 34            ; reading 4 bytes of the land
START_TICKS     = 20
DRAW_TICKS      = 46            ; drawing one lot
HUD_TICKS       = 20            ; one band of the bars
START_MONEY     = 12
WATER           = 2
HALL            = 3

; Called once when the room is entered, at power on and after RESET or SELECT.
        SUBROUTINE
PlayInit
        lda LANDN
        bne .have
        inc LANDN               ; power on: land 1
.have   lda #0
        sta GS
        sta LN
        sta QN
        sta SND
        sta PB
        lda #$80                ; fire held through a RESET marks nothing
        sta FH
        lda #NLOTS              ; nothing to draw yet
        sta DP
        lda #HUD_BANDS
        sta HUDN
        lda #1
        sta RPT
        sta BLINK
        ldx LANDN               ; where the land is: 85 to a slice, 24 bytes each
        dex
        txa
        ldy #SL_LANDS
        sec
.s      cmp #85
        bcc .in
        sbc #85
        iny
        bne .s
.in     sty LSL
        sta rp
        lda #0
        sta rp+1
        ldx #3                  ; times 8
.x8     asl rp
        rol rp+1
        dex
        bne .x8
        lda rp
        sta TMP
        lda rp+1
        sta TMPX
        asl rp                  ; times 16
        rol rp+1
        clc                     ; and 8 more
        lda rp
        adc TMP
        sta rp
        lda rp+1
        adc TMPX
        ora #$F0
        sta rp+1
        rts

; Called twice a frame. A = 0 the first time: read the controls then.
        SUBROUTINE
PlayWork
        cmp #0
        bne .units
        jsr PlaySwitches
        lda GS
        cmp #2
        bne .units
        jsr PlayInput
        jsr PlayTick
.units  lda GS
        cmp #2
        beq .draw
        cmp #1
        beq .start
        TIME_LEFT LOAD_TICKS
        bcc .wait
        jsr LandLoad
        jmp .units
.start  TIME_LEFT START_TICKS
        bcc .wait
        jsr GameStart
.wait   rts
.draw   lda QN                  ; lots that changed come first
        beq .hud
        TIME_LEFT DRAW_TICKS
        bcc .out
        dec QN
        ldx QN
        lda Q,x
        sta PP
        FAR SL_DRAW, LotDraw
        jmp .draw
.out    rts
.hud    lda HUDN                ; then the bars
        cmp #HUD_BANDS
        bcs .full
        TIME_LEFT HUD_TICKS
        bcc .out
        FAR SL_DRAW, HudBand
        inc HUDN
        jmp .draw
.full   lda DP                  ; then the whole board, if it is being drawn
        cmp #NLOTS
        bcs .out
        TIME_LEFT DRAW_TICKS
        bcc .out
        lda DP
        sta PP
        FAR SL_DRAW, LotDraw
        inc DP
        jmp .draw

; LandLoad: four bytes of the land, 16 lots, from ROM to the game's RAM.
; Each lot starts as nobody's.
        SUBROUTINE
LandLoad
        lda #4
        sta TMPX
.byte   ldy LN
        ldx LSL
        jsr RomRd
        sta SV
        lda LN
        asl
        asl
        sta PP                  ; the first of its four lots
        lda #4
        sta TMP
.lot    lda PP
        clc
        adc #G_LAND
        tax
        lda SV
        and #$03
        jsr Wr0
        ldx PP
        lda #0
        jsr Wr0
        txa
        clc
        adc #G_EXT
        tax
        lda #0
        jsr Wr0
        lsr SV
        lsr SV
        inc PP
        dec TMP
        bne .lot
        inc LN
        lda LN
        cmp #20
        beq .done
        dec TMPX
        bne .byte
        rts
.done   inc GS
        rts

; GameStart: Game.__init__. Each town has a full-size hall, its cursor on
; it, and its first money.
        SUBROUTINE
GameStart
        ldx #1
.town   stx PL
        txa
        clc
        adc #20                 ; the halls' lots follow the land
        tay
        ldx LSL
        jsr RomRd
        ldx PL
        sta CUR,x
        lda #START_MONEY
        sta MONEY,x
        lda #0
        sta TOOL,x
        sta PEOPLE,x
        lda #1
        sta HALLS,x
        lda HomeLot,x
        pha
        lda CUR,x
        tax
        pla
        jsr Wr0
        ldx PL
        dex
        bpl .town
        lda LANDN               ; the dice: Dice(land + 77), which starts at twice that and one
        asl
        sta DICE
        lda #0
        sta MONTH
        sta DP
        sta HUDN
        rol
        sta DICE+1
        lda DICE
        clc
        adc #155
        sta DICE
        bcc .nc
        inc DICE+1
.nc     lda #20
        sta TBAR
        inc GS
        rts
HomeLot .byte $1F, $2F          ; west's and east's: a hall, size 3
OwnerOf .byte $10, $20

; The switches and the colours, every frame. RESET starts the game again.
; SELECT starts it on the next land. The picture is dark until the whole
; board has been drawn once. TV type: colour is yellow and blue, black and
; white is light and dim.
        SUBROUTINE
PlaySwitches
        lda btnNew
        and #$03
        beq .sw
        and #$02
        beq .again
        inc LANDN
        bne .again
        inc LANDN               ; after 255 comes 1
.again  lda #ROOM_PLAY
        sta nextroom
.sw     ldx #0
        ldy #0
        lda #0
        sta COLUBK
        lda DP
        cmp #NLOTS
        bcc .dark
        lda GS
        cmp #2
        bcc .dark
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
        bne .set
.dark   lda #0
.set    stx colW
        sty colE
        sta colN
        stx hudW
        sty hudE
        inc FR
        lda #RAM_DL
        bit SWCHB               ; left difficulty at A: a filled picture. Every other frame
        bvc .bank               ; the towns' lines change over, so a picture is lit on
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
PlayTick
        inc BLINK
        lda BLINK
        and #$0F
        bne .snd
        lda CUR
        jsr Queue
.snd    lda SND
        beq .out
        dec SND
        bne .out
        lda #0
        sta AUDV0
.out    rts

; Queue: draw lot A again soon. More than the queue holds are let go.
        SUBROUTINE
Queue   ldx QN
        cpx #Q_SIZE
        bcs .no
        sta Q,x
        inc QN
.no     rts

; The first player's controls. The stick moves the cursor. Fire pressed and
; let go marks the lot. Fire held with left or right chooses the tool, and
; then letting go marks nothing.
        SUBROUTINE
PlayInput
        lda btn
        eor #$FF
        and PB
        tax                     ; bit 7: fire was let go this frame
        lda btn
        sta PB
        bmi .fire
        txa
        bpl .stick
        bit FH
        bmi .stick
        ldx #0
        jmp Mark
.fire   lda btnNew
        bpl .held
        lda #0
        sta FH
.held   lda joyNew
        and #$C0
        beq .done
        ldx TOOL
        asl                     ; carry: right
        bcc .left
        inx
        inx
.left   dex
        txa
        and #$03
        sta TOOL
        lda #$80
        sta FH
        lda #0
        sta HUDN
        jmp Tap
.stick  lda joy
        bne .push
        lda #1                  ; nothing pushed
        sta RPT
.done   rts
.push   lda joyNew
        bne .first
        dec RPT                 ; held: move again after a wait
        bne .done
        lda #6
        bne .move
.first  lda #16
.move   sta RPT
        lda CUR
        jsr Queue               ; where the cursor was
        lda joy
        ldx #0
        jsr MoveCur
        lda #1                  ; show the cursor at once where it lands
        sta BLINK
        lda CUR
        jmp Queue

; MoveCur: town X's cursor one lot, by the stick in A: bit 7 right, 6 left,
; 5 down, 4 up. Game.act. Keeps X.
        SUBROUTINE
MoveCur sta TMP
        ldy CUR,x
        bit TMP
        bpl .nr
        lda ColOf,y
        cmp #9
        bcs .nr
        iny
.nr     bit TMP
        bvc .nl
        lda ColOf,y
        beq .nl
        dey
.nl     lda TMP
        and #$20
        beq .nd
        cpy #70
        bcs .nd
        tya
        adc #10
        tay
.nd     lda TMP
        and #$10
        beq .nu
        cpy #10
        bcc .nu
        tya
        sbc #10
        tay
.nu     sty CUR,x
        rts

; Mark: town X marks the lot under its cursor for its tool, if it can be
; done and paid for. Game.mark.
        SUBROUTINE
Mark    stx PL
        lda CUR,x
        sta ML
        lda TOOL,x
        sta MK
        jsr Price
        bcc No
        ldx PL
        lda MONEY,x
        cmp COST
        bcc No
        sbc COST
        sta MONEY,x
        lda MF
        beq .new
        lda ML                  ; a rally: stronger for three months
        clc
        adc #G_EXT
        tax
        jsr Rd0
        ora #$0C
        jsr Wr0
        jmp .show
.new    lda MK                  ; the lot is this town's, of this kind, and bare
        asl
        asl
        ora OwnerOf,x
        sta TMP
        lda SV
        and #$40                ; a lot of its own that was cut off still is
        ora TMP
        ldx ML
        jsr Wr0
        lda MK
        cmp #HALL
        bne .show
        ldx PL
        inc HALLS,x
.show   lda ML
        jsr Queue
        lda #0
        sta HUDN
Tap     lda #8
        sta AUDC0
        lda #10
        sta AUDF0
        lda #4
        bne Sound
No      lda #6                  ; a low note: not here, or not enough money
        sta AUDC0
        lda #24
        sta AUDF0
        lda #10
Sound   sta SND
        lda #6
        sta AUDV0
        rts

; Price: what marking lot ML for kind MK costs town PL. Carry set: it can be
; done, COST is the price, MF is 1 for a rally, and SV is the lot as it was.
; Carry clear: it cannot. Whether the town has the money is not looked at.
; Game.price.
        SUBROUTINE
Price   lda ML
        clc
        adc #G_LAND
        tax
        jsr Rd0
        sta LD
        cmp #WATER
        beq .none
        ldx ML
        jsr Rd0
        sta SV
        ldy MK
        lda PriceOf,y
        sta COST
        ldx PL
        lda OwnerOf,x
        sta TMPX                ; this town's mark in a lot
        cpy #HALL
        bne .other
        lda SV                  ; a second hall: on a house of its own, full size, not cut off
        and #$7F
        eor TMPX
        cmp #$03
        bne .none
        lda HALLS,x
        cmp #2
        bcs .none
.new    lda #0
        sta MF
        sec
        rts
.other  lda SV
        and #$30
        bne .owned
        jsr Reaches             ; nobody's: it must touch the town
        bcc .none
        lda LD
        cmp #1
        bne .new
        inc COST                ; clearing wood
        inc COST
        bne .new
.owned  cmp TMPX
        bne .none               ; the rival's
        lda SV
        and #$0C
        cmp #$0C
        beq .none               ; a hall stays a hall
        lsr
        lsr
        cmp MK
        bne .new                ; another kind: it starts again, bare
        bit SV                  ; the kind it is: a rally, if it is built, joined
        bvs .none               ; and not rallied already
        lda SV
        and #$03
        beq .none
        lda ML
        clc
        adc #G_EXT
        tax
        jsr Rd0
        and #$0C
        bne .none
        lda #1
        sta MF
        sec
        rts
.none   clc
        rts

; Reaches: carry set if lot ML touches a built house or hall of the town
; whose mark is in TMPX. Game.reaches.
        SUBROUTINE
Reaches ldx ML
        cpx #10
        bcc .right
        txa
        sbc #10
        jsr .is
        bcs .yes
.right  ldx ML
        lda ColOf,x
        cmp #9
        beq .down
        inx
        txa
        jsr .is
        bcs .yes
.down   ldx ML
        cpx #70
        bcs .left
        txa
        adc #10
        jsr .is
        bcs .yes
.left   ldx ML
        lda ColOf,x
        beq .no
        dex
        txa
        jsr .is
        bcs .yes
.no     clc
.yes    rts
.is     tax
        jsr Rd0
        sta TMP
        and #$30
        cmp TMPX
        bne .not
        lda TMP
        and #$03
        beq .not
        lda TMP
        and #$0C
        beq .so
        cmp #$0C
        beq .so
.not    clc
        rts
.so     sec
        rts

