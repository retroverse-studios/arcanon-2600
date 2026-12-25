; The kit's table of rooms: the table, a card, and the whole reading.
RoomSlice  .byte SL_MENU, SL_CARD, SL_LIST
RoomInitLo .byte <(TaInit-1), <(CdInit-1), <(LsInit-1)
RoomInitHi .byte >(TaInit-1), >(CdInit-1), >(LsInit-1)
RoomWorkLo .byte <(TaWork-1), <(CdWork-1), <(LsWork-1)
RoomWorkHi .byte >(TaWork-1), >(CdWork-1), >(LsWork-1)
RoomKernLo .byte <(AsKernel-1), <(CdKernel-1), <(AsKernel-1)
RoomKernHi .byte >(AsKernel-1), >(CdKernel-1), >(AsKernel-1)
