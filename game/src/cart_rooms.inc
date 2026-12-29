; The rooms, in room-number order. The kit starts in room 0. The game has a
; display routine of its own, in the fixed slice. The second is the report's
; QR code, which the game goes to and comes back from by itself: never started.
RoomSlice  .byte SL_MENU, SL_CODE
RoomInitLo .byte <(PlayInit-1), <(CodeWork-1)
RoomInitHi .byte >(PlayInit-1), >(CodeWork-1)
RoomWorkLo .byte <(PlayWork-1), <(CodeWork-1)
RoomWorkHi .byte >(PlayWork-1), >(CodeWork-1)
RoomKernLo .byte <(ColKernel-1), <(CodeKernel-1)
RoomKernHi .byte >(ColKernel-1), >(CodeKernel-1)
