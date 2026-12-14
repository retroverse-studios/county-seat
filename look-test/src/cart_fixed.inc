; This cartridge's routines for the fixed slice: the ones that must run
; while cartridge RAM is in the window, when no room's code is.

; PutLot: the lot in pbuf to the picture. X = its column of 8 dots (0 to
; 11), Y = its top row as the kernel counts, 79 - row. pbuf is eight rows,
; top row first.
        SUBROUTINE
PutLot  lda #RAM_PIC
        sta $3E
        lda ColWLo,x
        sta wp
        lda ColWHi,x
        sta wp+1
        ldx #0
.row    lda pbuf,x
        sta (wp),y              ; never crosses a page: the kit's columns are laid so
        dey
        inx
        cpx #8
        bne .row
        lda curslice
        sta $3F
        rts

; BoardRd: A = lot X of the board. BoardWr: A to lot X. X is under 96, so
; neither index crosses a page. Both keep X.
        SUBROUTINE
BoardRd ldy #RAM_BOARD
        sty $3E
        lda $F000,x
        ldy curslice
        sty $3F
        rts

BoardWr ldy #RAM_BOARD
        sty $3E
        sta $F400,x
        ldy curslice
        sty $3F
        rts
