; Sound. One routine a frame writes both channels from what the game holds,
; so nothing else touches the sound registers.
;
; In a game (SoundFrame):
;   Channel 0 is the game's sounds. SND holds one: its kind in bits 5 to 7
;   and a count in bits 0 to 4, which runs down. The pitch can slide with
;   the count, and the sound fades as the count runs out.
;   Channel 1 is the clock: a soft tick as each month starts, twice a month
;   and louder in the last 30 seconds, four times in the last 10.
; On the title (Music): a tune of 64 steps, a melody on channel 0 and a bass
; on channel 1, a step every 16 frames. It keeps its place in two of the
; game's variables, which are free there.
;
; The pitches are from the Atari 2600 skill's table of notes that are in
; tune on an NTSC console. The tune is this game's own.
SND_TAP   = $20 | 4             ; a lot marked
SND_NO    = $40 | 10            ; not here, or not enough money
SND_GAIN  = $60 | 12            ; one player: a lot taken from the rival
SND_LOSS  = $80 | 12            ;   and one lost to it
SND_CLASH = $A0 | 8             ; two players: a lot changed hands
SND_HALL  = $C0 | 31            ; a hall fell
SND_WON   = $E0 | 12            ; the end
SND_LOST  = $00 | 12            ;   and the end when the computer won
MSTEP   = MONTH                 ; the tune: the step it is at
MPHASE  = TBAR                  ;   and frames, for the 16 of a step
TICK_C  = 12
        SUBROUTINE
SoundFrame
        jmp Concede             ; (concede.inc: every frame of a game comes this way, and on to here.
SoundOn                         ; It is no call, to spare the stack)
        ldx #0                  ; X and Y: the two volumes
        lda SND
        beq .ch1
        and #$1F
        sta TMP                 ; the count
        lda SND
        lsr
        lsr
        lsr
        lsr
        lsr
        tay                     ; the kind
        lda FxC,y
        sta AUDC0
        lda FxSlide,y
        beq .flat
        bmi .down
        lda TMP                 ; the pitch rises as the count falls
        clc
        adc FxF,y
        bne .f
.down   lda FxF,y               ; or falls
        sec
        sbc TMP
        jmp .f
.flat   lda FxF,y
        bne .f
        ldx TMP                 ; (no pitch of its own: a few notes, by the count)
        lda FanDown,x
        cpy #0
        beq .f
        lda FanUp,x
.f      sta AUDF0
        ldx FxVol,y
        cpx TMP
        bcc .rate
        ldx TMP                 ; fading out
.rate   lda FxRate,y
        and FR
        bne .ch1
        dec SND
        lda SND
        and #$1F
        bne .ch1
        sta SND
.ch1    ldy #0
        lda GS
        cmp #2
        bne .write
        lda #TICK_C
        sta AUDC1
        lda MONTH
        cmp #MONTHS-5
        bcs .fast
        cmp #MONTHS-15
        bcs .mid
        lda #8                  ; a month: 120 frames
        sta AUDF1
        lda TICK
        cmp #2
        bcs .write
        ldy #3
        bne .write
.mid    lda #6
        sta AUDF1
        lda TICK
        and #63
        cmp #3
        bcs .write
        ldy #6
        bne .write
.fast   lda #4
        sta AUDF1
        lda TICK
        and #31
        cmp #3
        bcs .write
        ldy #9
.write  lda SETS                ; the settings: no sound
        and #$20
        beq .on
        ldx #0
        ldy #0
.on     stx AUDV0
        sty AUDV1
        rts

;        lost tap  no  gain loss clash hall won
FxC     .byte 4,  8,  6,  4,  12,  8,   8,  4
FxF     .byte 0,  10, 24, 14, 31,  18,  31, 0
FxSlide .byte 0,  0,  0,  1,  $FF, 0,   $FF, 0
FxVol   .byte 6,  6,  6,  5,  5,   6,   10, 6
FxRate  .byte 7,  0,  0,  0,  0,   0,   1,  7
;             -  C6 C6 C6 C6 C6 C6 G5 G5 E5 E5 C5 C5      (read from the end: the count runs down)
FanUp   .byte 14, 14, 14, 14, 14, 14, 14, 19, 19, 23, 23, 29, 29
FanDown .byte 29, 29, 29, 29, 29, 29, 29, 26, 26, 23, 23, 19, 19

; Recorder: every frame of a game, and after it. When a month's sums are
; done it keeps who is ahead and by how many people (63 at most), the last
; month the lead changed hands, and the month the gap had moved most in
; five, each way. Every fifth month it then copies the board to a RAM
; bank, a few lots a frame. card.inc shows them after the game;
; tools/gen.py's leads() and turn() are the same sums in Python.
S_TAKEN = 0                     ; in RAM bank RAM_S: lots each town took,
S_DONE  = 2                     ;   the last month kept,
S_SNAP  = 3                     ;   the next lot of the board being copied (80: none),
S_SNAPN = 4                     ;   which board that is,
S_FLIP  = 5                     ;   the month the lead last changed hands (0: never),
S_LAST  = 6                     ;   the last lead that was not level,
S_UP    = 7                     ;   the most the first town gained in five months, and when,
S_DOWN  = 9                     ;   and the second town;
S_KEPT  = 11                    ;   each town's people as the month's sums ended;
S_SAVE  = 13                    ;   PEOPLE, MONEY and TBAR while the game is shown again,
S_CUR   = 18                    ;   and the first town's cursor while the card is;
S_ROOM  = 19                    ;   0 not yet looked, 1 the cartridge has the RAM to keep boards, 2 it has not;
S_LEADS = 20                    ;   and for the report (pack.inc): how many times the lead changed hands,
S_FULL  = 21                    ;   each town's months that ended with all the money it may have,
S_CUT   = 23                    ;   its lots cut off each month, added up, 255 at most,
S_MARKS = 25                    ;   and the lots it marked, 255 at most;
S_TMON  = 27                    ;   and the month of the turn, once the card has worked it out;
S_HOLD  = 28                    ; and conceding (concede.inc): frames the ask has been held, or who asked,
S_GAVE  = 29                    ;   and who conceded: 0 nobody, 1 the first town, 2 the second
; (a month's lead each from S_HIST on, 151 of them)
S_CARD  = 240                   ; the report card's five lines and whose it is (card.inc),
S_TURN  = 246                   ;   and the turn's
; In the same bank, on pages of their own, for the report too:
SP_PEO  = $F100                 ; each town's people every fifth month, by twos: 64 bytes,
SP_TOOK = $F140                 ;   and the lots each had taken by then
        SUBROUTINE
SRd     ldy #RAM_S
        jmp RdB
SWr     ldy #RAM_S
        jmp WrB
Recorder
        lda MS
        bne .out
        ldx #S_SNAP
        jsr SRd
        cmp #NLOTS
        bcc .snap
        ldx #S_DONE
        jsr SRd
        cmp MONTH
        bne .month
.out    rts
.snap   sta TMP                 ; the next lot
        ldx #S_SNAPN
        jsr SRd
        ldy #SNAP_BANK          ; three boards to a bank
.third  cmp #3
        bcc .where
        sbc #3
        iny
        bne .third
.where  tax
        lda Eighty,x
        sta SV
        sty TMPX
.copy   TIME_LEFT 4
        bcc .kept
        ldx TMP
        jsr Rd0
        pha
        lda TMP
        clc
        adc SV
        tax
        pla
        ldy TMPX
        jsr WrB
        inc TMP
        lda TMP
        cmp #NLOTS
        bcc .copy
.kept   ldx #S_SNAP
        lda TMP
        jmp SWr
.month  ldx #S_KEPT+1            ; the lead, the first town's people over the second's
        jsr SRd
        sta TMPX
        dex
        jsr SRd
        sta TMP
        sec
        sbc TMPX
        bcs .pos
        lda TMPX
        sec
        sbc TMP
        cmp #LEAD_MOST+1
        bcc .neg
        lda #LEAD_MOST
.neg    eor #$FF
        clc
        adc #1
        jmp .lead
.pos    cmp #LEAD_MOST+1
        bcc .lead
        lda #LEAD_MOST
.lead   sta TMP
        lda MONTH
        clc
        adc #S_HIST
        tax
        lda TMP
        jsr SWr
        lda TMP
        beq .level
        ldx #S_LAST
        jsr SRd
        cmp #0
        beq .first
        eor TMP
        bpl .first
        ldx #S_FLIP             ; the lead changed hands
        lda MONTH
        jsr SWr
        ldx #S_LEADS
        jsr SRd
        clc
        adc #1
        jsr SWr
.first  ldx #S_LAST
        lda TMP
        jsr SWr
.level  lda MONTH
        cmp #5
        bcc .done
        clc
        adc #S_HIST-5
        tax
        jsr SRd                 ; five months before
        sta TMPX
        lda TMP
        sec
        sbc TMPX
        beq .done
        ldx #S_UP               ; (leads are -63 to 63, so the difference's sign is its top bit)
        cmp #0
        bpl .most
        eor #$FF
        clc
        adc #1
        ldx #S_DOWN
.most   sta TMPX
        jsr SRd
        cmp TMPX
        bcs .done
        lda TMPX
        jsr SWr
        inx
        lda MONTH
        jsr SWr
.done   ldx #S_DONE
        lda MONTH
        jsr SWr
        ldx #S_ROOM             ; in a game's first month: is there RAM for the boards?
        jsr SRd
        cmp #0
        bne .known
; The boards go in RAM banks up to the sixteenth. A cartridge with fewer
; shows a lower bank again in a higher one's place, and a board kept there
; would be written over the game. So a mark goes in the sixteenth bank,
; then others in the banks it could be: if the first is still there, the
; banks are all different. (Byte 255 of each is spare.)
        ldx #255
        lda #$15
        ldy #15
        jsr WrB
        lda #$07
        ldy #7
        jsr WrB
        lda #$03
        ldy #3
        jsr WrB
        ldy #15
        jsr RdB
        ldy #1
        cmp #$15
        beq .room
        iny
.room   tya
        ldx #S_ROOM
        jmp SWr
.known
        lda MONTH               ; every fifth month, the board
        ldy #0
.five   cmp #5
        bcc .rem
        sbc #5
        iny
        bne .five
.rem    tax
        bne .no
        tya
        beq .no                 ; (not the bare land the game starts with)
        sta TMP
        asl                     ; the people and the lots taken, for the report
        sta rp
        lda #>SP_PEO
        sta rp+1
        ldx #S_KEPT
        jsr .two
        ldx #S_TAKEN
        jsr .two
        ldx #S_ROOM
        jsr SRd
        cmp #1
        bne .no                 ; (nowhere to keep it)
        lda TMP
        ldx #S_SNAPN
        jsr SWr
        lda #0
        ldx #S_SNAP
        jmp SWr
.no     rts
.two    ldy #0                  ; two bytes from X on to rp, and rp on to the next table
.t      sty TMPX
        jsr SRd
        inx
        stx SV
        ldx #RAM_S
        ldy TMPX
        jsr RamWr
        ldx SV
        iny
        cpy #2
        bcc .t
        lda rp
        clc
        adc #SP_TOOK-SP_PEO
        sta rp
        rts
Eighty  .byte 0, 80, 160

        SUBROUTINE
Music   inc MPHASE
        lda MPHASE
        and #$0F
        sta TMP                 ; frames into the step
        bne .play
        inc MSTEP
        lda MSTEP
        and #63
        sta MSTEP
.play   ldy MSTEP
        ldx #0
        lda Melody,y
        beq .bass
        pha
        and #$0F
        tax
        lda NoteC,x
        sta AUDC0
        lda NoteF,x
        sta AUDF0
        ldx #3                  ; a held note
        pla
        bmi .bass
        lda TMP                 ; a new one: louder, falling to that
        lsr
        lsr
        eor #$07
        sec
        sbc #1                  ; 6, 5, 4, 3
        tax
.bass   stx TMPX
        ldx #0
        lda Bass,y
        beq .write
        tay
        lda NoteC,y
        sta AUDC1
        lda NoteF,y
        sta AUDF1
        lda #5                  ; plucked: gone in five frames
        sec
        sbc TMP
        bcc .write
        tax
.write  ldy TMPX
        lda SETS
        and #$20
        beq .mon
        ldx #0
        ldy #0
.mon    sty AUDV0
        stx AUDV1
        jmp MenuBack

;             -  C5  D5  E5  G5  A5  C6  A4  E3  F3  G3  A3  C4  D4  E4
NoteC   .byte 0, 4,  4,  4,  4,  4,  4,  12, 12, 12, 12, 12, 12, 12, 12
NoteF   .byte 0, 29, 26, 23, 19, 17, 14, 11, 31, 29, 26, 23, 19, 17, 15
HOLD    = $80                   ; the note before, held
Melody  .byte 3, HOLD|3, 4, HOLD|4, 5, HOLD|5, 4, HOLD|4
        .byte 3, HOLD|3, 2, HOLD|2, 1, HOLD|1, HOLD|1, HOLD|1
        .byte 5, HOLD|5, 5, 4, 3, HOLD|3, 2, HOLD|2
        .byte 4, HOLD|4, HOLD|4, HOLD|4, 0, 0, 2, 3
        .byte 3, HOLD|3, 4, HOLD|4, 5, HOLD|5, 6, HOLD|6
        .byte 5, HOLD|5, 4, HOLD|4, 3, HOLD|3, HOLD|3, HOLD|3
        .byte 2, HOLD|2, 3, 2, 1, HOLD|1, 7, HOLD|7
        .byte 1, HOLD|1, HOLD|1, HOLD|1, HOLD|1, HOLD|1, 0, 0
Bass    .byte 12, 0, 10, 0, 12, 0, 10, 0
        .byte 12, 0, 10, 0, 12, 0, 10, 0
        .byte 9, 0, 12, 0, 9, 0, 12, 0
        .byte 10, 0, 13, 0, 10, 0, 13, 0
        .byte 12, 0, 10, 0, 12, 0, 10, 0
        .byte 11, 0, 14, 0, 11, 0, 14, 0
        .byte 9, 0, 12, 0, 10, 0, 13, 0
        .byte 12, 0, 10, 0, 12, 0, 0, 0
