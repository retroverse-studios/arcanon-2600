; The kit's table of rooms: the table, a card, the whole reading, and the QR code.
RoomSlice  .byte SL_MENU, SL_CARD, SL_LIST, SL_QR
RoomInitLo .byte <(TaInit-1), <(CdInit-1), <(LsInit-1), <(QrInit-1)
RoomInitHi .byte >(TaInit-1), >(CdInit-1), >(LsInit-1), >(QrInit-1)
RoomWorkLo .byte <(TaWork-1), <(CdWork-1), <(LsWork-1), <(QrWork-1)
RoomWorkHi .byte >(TaWork-1), >(CdWork-1), >(LsWork-1), >(QrWork-1)
RoomKernLo .byte <(AsKernel-1), <(CdKernel-1), <(AsKernel-1), <(QrKernel-1)
RoomKernHi .byte >(AsKernel-1), >(CdKernel-1), >(AsKernel-1), >(QrKernel-1)
