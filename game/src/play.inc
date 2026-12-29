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
;   byte 80+n    bits 0-1 months it cannot be taken; bits 2-3 months rallied;
;                bit 7 the lot must be drawn again
;   byte 160+n   bits 0-1 the land: 0 plain, 1 wood, 2 water, 3 a crossroads;
;                bit 7 the lot is at the right edge, bit 6 at the left
; While the month's sums are being done (month.inc), bit 7 of byte n is
; theirs: first "joined to a hall", then "taken".
;
; The picture is 768 bytes in another bank that ColKernel, in the fixed
; slice, reads line by line. LotDraw, in a slice of its own (draw.inc),
; writes one lot's share of them.

LOAD_TICKS      = 34            ; reading 4 bytes of the land
START_TICKS     = 34
DRAW_TICKS      = 46            ; drawing one lot
HUD_TICKS       = 25            ; one band of the bars. The widest, who is ahead, has taken 20
SCAN_TICKS      = 20            ; looking for a lot to draw again
REC_TICKS       = 26            ; keeping a month's lead
MONTH_TICKS     = 8             ; the least a piece of the month's sums is given
START_MONEY     = 12
WATER           = 2
HALL            = 3

; Called once when the room is entered, at power on and after RESET or SELECT.
        SUBROUTINE
PlayInit
        lda LANDN
        bne .have
        inc LANDN               ; power on: land 1, one player, a normal rival, and the title
        inc OPT
        jsr .have
; MenuEnter: show the title and options.
MenuEnter
        lda #6
        sta GS
        lda #0
        sta QN
        sta MSTEP               ; the tune, from its start
        sta MPAGE
        lda #4
        sta MROW
        rts
.have   lda #HUD_TOP            ; (the display routine's, before its first frame)
        sta hudstop
        lda #0
        sta GS
        sta LN
        sta QN
        sta SND
        lda #$C0                ; fire held through a RESET marks nothing
        sta PB
        sta PB+1
        lda #$FF
        sta PEND
        sta PEND+1
        lda #NLOTS              ; nothing to draw yet
        sta DP
        lda #HUD_BANDS
        sta HUDN
        lda #1
        sta RPT
        sta RPT+1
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
; What time is left goes, in this order, to lots waiting to be drawn, to
; the month's sums, to the bars, and to finding lots that changed.
        SUBROUTINE
PlayWork
        cmp #0
        bne .units
        jsr PlaySwitches
        lda GS
        cmp #6
        bne .game
        FAR SL_OPTS, MenuInput
.title  rts
.game   cmp #2                  ; (while the land is read, the call would lose its place in it)
        bcc .units
        FAR SL_OPTS, SoundFrame
        lda GS
        cmp #3
        bcc .on
        FAR SL_AFTER, Over      ; the game is over: the report card, and the game shown again
.on     lda GS
        cmp #2
        bne .units
        jsr PlayInputs
        jsr PlayTick
.units  lda GS
        cmp #6                  ; the title, or the report card: nothing of the board's
        bcs .title
        cmp #2
        bcs .draw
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
.draw   TIME_LEFT REC_TICKS     ; what the report card will want is kept first (sound.inc)
        bcc .wait
        FAR SL_OPTS, Recorder
        lda MS
        cmp #MS_MONEY           ; these two passes of the sums keep counts in pbuf,
        beq .month              ; so nothing is drawn until they are done
        cmp #MS_PAY
        beq .month
        lda QN                  ; lots that changed come first
        beq .sums
        TIME_LEFT DRAW_TICKS
        bcc .out
        dec QN
        ldx QN
        lda Q,x
        sta PP
        FAR SL_DRAW, LotDraw
        jmp .draw
.sums   lda MS
        beq .hud
.month  TIME_LEFT MONTH_TICKS
        bcc .out
        FAR SL_MONTH, MonthStep
        bcc .out                ; out of time
        lda MS
        bne .draw               ; a pass done: on to the next
        ldx #S_KEPT             ; the month is over: each town's people, before anything else is built,
        lda PEOPLE
        ldy #RAM_S
        jsr WrB
        inx
        lda PEOPLE+1
        ldy #RAM_S
        jsr WrB
        jsr Waiting             ; and the marks that waited for it
        jsr Idle
        jmp .draw
.out    rts
.hud    lda HUDN                ; then the bars
        cmp #HUD_BANDS
        bcs .scan
        TIME_LEFT HUD_TICKS
        bcc .out
        FAR SL_DRAW, HudBand
        inc HUDN
        jmp .draw
.scan   ldx DP                  ; then any lot marked to be drawn again
        cpx #NLOTS
        bcs .words
        TIME_LEFT SCAN_TICKS
        bcc .out
        jsr Dirty
        bcc .none
        stx DP
        inc DP
        txa
        jsr Queue
        jmp .draw
.none   lda #NLOTS
        sta DP
        rts
.words  lda GS                  ; and last, when the game is over, who won
        cmp #3
        bcs .won
        bit OPT                 ; or, while it is on, the computer rival thinks
        bmi .done
        lda AS
        cmp #3
        bcs .done
        FAR SL_RIVAL, RivalStep
        rts
.won    lda MI                  ; first, if there was fog, every lot again as it is
        bpl .ban
        TIME_LEFT SCAN_TICKS
        bcc .done
        lda MI
        sec
        sbc #256-NLOTS
        jsr Queue
        inc MI
        jmp .draw
.ban    lda MI
        cmp #BANNER_STEPS
        bcs .done
        TIME_LEFT DRAW_TICKS
        bcc .done
        FAR SL_DRAW, Banner
        inc MI
.done   rts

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
        ldy PP                  ; the lot's column: mark the two edges
        pha
        lda ColOf,y
        beq .ledge
        cmp #9
        bne .mid
        pla
        ora #$80
        bne .land
.ledge  pla
        ora #$40
        bne .land
.mid    pla
.land   jsr Wr0
        ldx PP
        lda #0
        jsr Wr0
        txa
        clc
        adc #G_EXT
        tax
        lda #$80                ; to be drawn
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
        lda #0
        sta MS
        sta MI
        sta TICK
        sta FR                  ; nothing shown yet
        ldx #S_HIST             ; nor a lot taken, nor a month kept, for the report card
.keep   ldy #RAM_S
        jsr WrB
        dex
        bpl .keep
        ldx #S_SNAP             ; and no board is being kept
        lda #NLOTS
        ldy #RAM_S
        jsr WrB
        lda #0
        lda SETS                ; (the settings are kept)
        and #$E0
        sta SHORT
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
        bit OPT  
        bmi .people
        FAR SL_RIVAL, RivalInit
.people inc GS
        rts
HomeLot .byte $1F, $2F          ; west's and east's: a hall, size 3
OwnerOf .byte $10, $20

; The switches and the colours, every frame. RESET starts the game again.
; SELECT goes to the title and options. The picture is dark until the whole
; board has been drawn once. TV type: colour is yellow and blue, black and
; white is light and dim.
        SUBROUTINE
PlaySwitches
        lda btnNew
        and #$03
        beq .sw
        and #$02
        beq .again
        lda GS                  ; SELECT: the title and options. There, it is theirs
        cmp #6
        beq .sw
        jsr MenuEnter
        lda btnNew              ; (and this press is not its "next row")
        and #$FD
        sta btnNew
        jmp .sw
.again  lda #ROOM_PLAY
        sta nextroom
.sw     ldx #0
        ldy #0
        lda #0
        sta COLUBK
        lda GS
        cmp #2
        bcc .dark
        bne .lit                ; over: stay lit
        lda FR                  ; the first picture of a game: dark until it is whole
        bne .lit
        lda DP
        cmp #NLOTS
        bcc .dark
        inc FR
.lit    lda SWCHB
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
        lda GS                  ; over: the time bar is whole, in the winner's colour.
        cmp #3                  ; A draw leaves it white
        bne .not0
        stx colN
.not0   cmp #4
        bne .not1
        sty colN
.not1   lda GS                  ; the time bar takes the sprites' colours: white, or the winner's,
        cmp #2                  ; and in the last 30 seconds it flashes red
        bne .tb
        lda MONTH
        cmp #MONTHS-15
        bcc .tb
        lda BLINK
        and #$10
        beq .tb
        lda #$42
        bne .tb2
.tb     lda colN
.tb2    sta COLUP0
        sta COLUP1
        lda FR
        beq .frame0
        inc FR
        bne .frame0
        inc FR                  ; never 0 again: 0 is "nothing shown yet"
.frame0
        lda #RAM_DL
        bit SWCHB               ; the settings, or left difficulty at A: a filled picture.
        bvs .fill
        bit SETS
        bvc .bank               ; Every other frame the towns' lines change over, so a picture is lit on
.fill
        lda FR                  ; every line, half the time
        lsr
        lda #RAM_DL
        bcc .bank
        stx colE
        sty colW
        lda #RAM_DL2
.bank   sta dlbank
        rts

; Every frame of play: the cursors blink, a sound ends, and when a month
; of frames has gone by the month's sums start.
        SUBROUTINE
PlayTick
        inc BLINK
        lda BLINK
        and #$0F
        bne .snd
        lda CUR
        jsr Queue
        lda CUR+1
        jsr Queue
        lda HUDN                ; and the pointers over the tools
        cmp #POINTER_BAND
        bcc .snd
        lda #POINTER_BAND
        sta HUDN
.snd    inc TICK
        lda TICK
        cmp #MONTH_FRAMES
        bcc .out
        lda MS                  ; (the last month's sums are never still going)
        bne .out
        sta TICK
        inc MS
.out    rts

; Queue: draw lot A again soon. More than the queue holds are let go.
        SUBROUTINE
Queue   ldx QN
        cpx #Q_SIZE
        bcs .no
        sta Q,x
        inc QN
.no     rts

; The two players' controls. The stick moves the cursor. Fire pressed and
; let go marks the lot. Fire held with left or right chooses the tool, and
; then letting go marks nothing. The first player's are as the kit read
; them; the second's are read here, into the same form.
        SUBROUTINE
PlayInputs
        lda joy
        sta IJ
        lda joyNew
        sta IN
        lda btn
        sta IB
        ldx #0
        jsr PlayInput
        bit OPT                 ; one player: the computer has the second town
        bmi .two
        jmp Hand
.two    lda SWCHA
        eor #$FF
        asl
        asl
        asl
        asl
        sta IJ
        lda PJ1
        eor #$FF
        and IJ
        sta IN
        lda IJ
        sta PJ1
        lda INPT5
        eor #$FF
        sta IB
        ldx #1
; PlayInput: town X's stick is IJ, what of it is newly pushed IN, and fire
; is bit 7 of IB.
PlayInput
        stx PL
        lda PB,x
        sta TMPX                ; fire as it was
        bit IB
        bmi .fire
        lda #0
        sta PB,x
        bit TMPX
        bpl .stick              ; it was not held
        bvs .stick              ; it was, and chose a tool
        lda CUR,x               ; fire let go: mark
        ldy MS
        beq .now
        sta PEND,x              ; the month's sums are being done: when they end
        rts
.now    sta ML
        jmp Mark
.fire   lda TMPX
        ora #$80
        sta PB,x
        lda IN
        and #$C0
        beq .done
        ldy TOOL,x
        asl                     ; carry: right
        bcc .left
        iny
        iny
.left   dey
        tya
        and #$03
        sta TOOL,x
        lda PB,x
        ora #$40
        sta PB,x
        jsr Wake                ; show the pointer at once where it lands
        lda #0
        sta HUDN
        jmp Tap
.stick  lda IJ
        bne .push
        lda #1                  ; nothing pushed
        sta RPT,x
.done   rts
.push   lda IN
        bne .first
        dec RPT,x               ; held: move again after a wait
        bne .done
        lda #6
        bne .move
.first  lda #16
.move   sta RPT,x
        lda CUR,x
        jsr Queue               ; where the cursor was
        ldx PL
        lda IJ
        jsr MoveCur
        jsr Wake                ; show the cursors at once
        ldx PL
        lda CUR,x
        jmp Queue

; Wake: the cursors and the pointers show from now, for a full turn of the
; blink. If they were hidden they are drawn again. Loses X.
        SUBROUTINE
Wake    lda BLINK
        ldx #1
        stx BLINK
        and #$10
        beq .shown
        lda CUR
        jsr Queue
        lda CUR+1
        jsr Queue
        lda HUDN
        cmp #POINTER_BAND
        bcc .shown
        lda #POINTER_BAND
        sta HUDN
.shown  rts

; Idle: the land or the money has changed. If the computer rival has no
; target, it chooses again; one it has, it keeps until it has made the mark
; or the mark cannot be made. Rethink: it chooses again whatever.
        SUBROUTINE
Idle    lda AS
        cmp #3
        beq .out
Rethink bit OPT  
        bmi .out
        lda #1
        sta AS
        lda #0
        sta AI
.out    rts

; Hand: the computer rival's stick. Every so many frames, while it has a
; target: one lot nearer it, across first; or one tool nearer the one it
; wants; or, there with the tool and the money, the mark. Rival.choose.
        SUBROUTINE
Hand    lda AS
        cmp #3
        bne .out
        lda MS
        bne .out                ; not while the month's sums are done
        dec ATICK
        bne .out
        ldx #R_LEVEL
        jsr Rd0
        tay
        lda HandWait,y
        sta ATICK
        ldx #R_TLOT
        jsr Rd0
        sta ML
        inx
        jsr Rd0
        sta MK
        ldy CUR+1
        cpy ML
        beq .there
        ldx ML
        lda ColOf,x
        cmp ColOf,y
        beq .row
        lda #$80
        bcs .move
        lda #$40
        bne .move
.row    lda #$20
        cpy ML
        bcc .move
        lda #$10
.move   pha
        tya
        jsr Queue
        pla
        ldx #1
        jsr MoveCur
        lda CUR+1
        jmp Queue
.there  lda TOOL+1
        cmp MK
        beq .fire
        clc
        adc #1
        and #$03
        sta TOOL+1
        lda #0
        sta HUDN
.out    rts
.fire   lda #1
        sta PL
        jsr Price
        bcc Rethink             ; it cannot be done now
        lda MONEY+1
        cmp COST
        bcc .out                ; it waits for the money
        ldx #R_FIRED
        lda ML
        jsr Wr0
        lda #4                  ; the target is spent
        sta AS
        ldx #1
        jmp Mark
HandWait .byte 45, 30, 15       ; easy, normal, hard: frames to a move

; Waiting: the month's sums are done. Each town's mark that waited for
; them is made now, the first town's first.
        SUBROUTINE
Waiting ldx #0
        jsr .one
        ldx #1
.one    lda PEND,x
        bmi .none
        sta ML
        lda #$FF
        sta PEND,x
        lda GS                  ; unless the game ended
        cmp #2
        beq Mark
.none   rts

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

; Mark: town X marks lot ML for its tool, if it can be done and paid for.
; Game.mark.
        SUBROUTINE
Mark    stx PL
        lda TOOL,x
        sta MK
        jsr Price
        bcs .can
.no     jmp No
.can    ldx PL
        lda MONEY,x
        cmp COST
        bcc .no
        sbc COST
        sta MONEY,x
        txa                     ; counted, for the report
        clc
        adc #S_MARKS
        tax
        ldy #RAM_S
        jsr RdB
        clc
        adc #1
        beq .most
        ldy #RAM_S
        jsr WrB
.most   ldx PL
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
.new    lda SV                  ; a building of its own comes down: its people go
        and #$30
        beq .bare
        lda SV
        and #$03
        beq .bare
        tay                     ; a house holds as many as its size
        lda SV
        and #$0C
        beq .house
        ldy #0
.house  lda LD
        cmp #3
        bne .lose
        tya                     ; and a crossroads counts 4 while it is built on
        clc
        adc #R_PRIZE_PEOPLE
        tay
.lose   sty TMP
        lda PEOPLE,x
        sec
        sbc TMP
        sta PEOPLE,x
.bare   lda MK                  ; the lot is this town's, of this kind, and bare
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
.show   jsr Idle
        lda ML
        jsr Queue
        lda #0
        sta HUDN
Tap     lda PL                  ; a tap for a player's mark; the computer's makes no sound
        beq .tap
        bit OPT
        bpl .hush
.tap    lda #SND_TAP
        bne Sound
No      lda #SND_NO             ; a low note: not here, or not enough money
Sound   sta SND                 ; (sound.inc plays it)
.hush   rts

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
        and #$03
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

