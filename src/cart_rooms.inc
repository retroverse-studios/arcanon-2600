; The kit's table of rooms: the table, and a card.
RoomSlice  .byte SL_MENU, SL_CARD
RoomInitLo .byte <(TaInit-1), <(CdInit-1)
RoomInitHi .byte >(TaInit-1), >(CdInit-1)
RoomWorkLo .byte <(TaWork-1), <(CdWork-1)
RoomWorkHi .byte >(TaWork-1), >(CdWork-1)
RoomKernLo .byte <(AsKernel-1), <(CdKernel-1)
RoomKernHi .byte >(AsKernel-1), >(CdKernel-1)
