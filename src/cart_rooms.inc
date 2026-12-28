; The kit's table of rooms: the table, a card, the whole reading, the QR code, the title and the reader.
; After them, how it works.
RoomSlice  .byte SL_MENU, SL_CARD, SL_LIST, SL_QR, SL_TITLE, SL_READER, SL_HOW
RoomInitLo .byte <(TaInit-1), <(CdInit-1), <(LsInit-1), <(QrInit-1), <(TiInit-1), <(RdInit-1), <(HowInit-1)
RoomInitHi .byte >(TaInit-1), >(CdInit-1), >(LsInit-1), >(QrInit-1), >(TiInit-1), >(RdInit-1), >(HowInit-1)
RoomWorkLo .byte <(TaWork-1), <(CdWork-1), <(LsWork-1), <(QrWork-1), <(TiWork-1), <(RdWork-1), <(HowWork-1)
RoomWorkHi .byte >(TaWork-1), >(CdWork-1), >(LsWork-1), >(QrWork-1), >(TiWork-1), >(RdWork-1), >(HowWork-1)
RoomKernLo .byte <(AsKernel-1), <(CdKernel-1), <(AsKernel-1), <(QrKernel-1), <(AsKernel-1), <(AsKernel-1), <(HowKernel-1)
RoomKernHi .byte >(AsKernel-1), >(CdKernel-1), >(AsKernel-1), >(QrKernel-1), >(AsKernel-1), >(AsKernel-1), >(HowKernel-1)
