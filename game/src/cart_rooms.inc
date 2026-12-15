; The rooms, in room-number order. The kit starts in room 0. The game has a
; display routine of its own, in the fixed slice.
RoomSlice  .byte SL_MENU
RoomInitLo .byte <(PlayInit-1)
RoomInitHi .byte >(PlayInit-1)
RoomWorkLo .byte <(PlayWork-1)
RoomWorkHi .byte >(PlayWork-1)
RoomKernLo .byte <(ColKernel-1)
RoomKernHi .byte >(ColKernel-1)
