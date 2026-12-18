# Serial and Wi-Fi port

The F256 has a simple UART for serial communications. This UART can be used to provide an RS-232 serial connection (via an IDC header on the board compatible with IDC to DE-9 cables) or a Wi-Fi serial connection using an ESP8266 Feather adapter board. The UART is compatible with the standard 16750.

```{table} UART registers
:name: tab:uart_reg
:class: cell-spans

|  Address   |  R/W  | Name  |         7          |   6   |   5    |   4   |   3   |   2   |   1   |   0   |
| :--------: | :---: | :---: | :----------------: | :---: | :----: | :---: | :---: | :---: | :---: | :---: |
| DLAB = `0` |   >   |   >   |         >          |   >   |   >    |   >   |   >   |   >   |   >   |   >   |
|  `$D630`   |   R   | `RXD` |      RX_DATA       |   >   |   >    |   >   |   >   |   >   |   >   |   >   |
|  `$D630`   |   W   | `TXR` |      TX_DATA       |   >   |   >    |   >   |   >   |   >   |   >   |   >   |
|  `$D631`   |  R/W  | `IER` |        ---         |   >   |   >    |   >   | STAT  |  ERR  |  TXE  |  RXA  |
|  `$D632`   |   R   | `ISR` |        ---         |   >   |   >    |   >   | STAT  |  ERR  |  TXE  |  RXA  |
|  `$D632`   |   W   | `FCR` |        RXT         |   >   | FIFO64 |  ---  |  ---  |  TXR  |  RXR  | FIFOE |
|  `$D633`   |  R/W  | `LCR` |        DLAB        |  ---  | PARITY |   >   |   >   | STOP  | DATA  |   >   |
|  `$D634`   |  R/W  | `MCR` |        ---         |   >   |   >    | LOOP  | OUT2  | OUT1  |  RTS  |  DTR  |
|  `$D635`   |   R   | `LSR` |        ERR         | TEMT  |  THRE  |  BI   |  FE   |  PE   |  OE   |  DR   |
|  `$D636`   |  R/W  | `MSR` |        DCD         |  RI   |  DSR   |  CTS  | DDCD  | TERI  | DDSR  | DCTS  |
|  `$D637`   |   R   | `SPR` |    scratch data    |   >   |   >    |   >   |   >   |   >   |   >   |   >   |
| DLAB = `1` |   >   |   >   |         >          |   >   |   >    |   >   |   >   |   >   |   >   |   >   |
|  `$D630`   |  R/W  | `DLL` |        DIV7        | DIV6  |  DIV5  | DIV4  | DIV3  | DIV2  | DIV1  | DIV0  |
|  `$D631`   |  R/W  | `DLH` |       DIV15        | DIV14 | DIV13  | DIV12 | DIV11 | DIV10 | DIV9  | DIV8  |
|  `$D632`   |   W   | `PSD` | prescaler division |   >   |   >    |   >   |   >   |   >   |   >   |   >   |
```

`RXD`
: (read only) register contains data from the receive FIFO

`TXR`
: (write only) writing a byte stores it in the transmission FIFO to be sent over the serial connection

`IER`
: this is the interrupt enable register. There are flags for each of the four conditions that the UART can use to trigger an interrupt

`ISR`
: this is the interrupt STAT register. There are flags for each of the four conditions that can trigger an interrupt

`FCR`
: FIFO control register. This register controls the FIFOs for transmission and receiving:

   RXT
   : sets the number of characters in the receive FIFO to trigger an interrupt. See {tableref}`uart_rx_trig`.

   FIFO64
   : enables the 64 byte FIFO

   TXR
   : if set, clear the transmition FIFO

   RXR
   : if set, clear the receive FIFO

   FIFOE
   : if set, the FIFOs are enabled. Otherwise, only a single character can be waiting to send or pending a read

```{table} UART data length
:name: tab:uart_data

| LCR1  | LCR0  | Length |
| :---: | :---: | :----: |
|  `0`  |  `0`  |   5    |
|  `0`  |  `1`  |   6    |
|  `1`  |  `0`  |   7    |
|  `1`  |  `1`  |   8    |
```

```{table} UART stop bits
:name: tab:uart_stop

| LCR2  | Stop Bits |
| :---: | :-------: |
|  `0`  |     1     |
|  `1`  | 1.5 or 2  |
```

```{table} UART parity
:name: tab:uart_parity

| LCR5  | LCR4  | LCR3  | Parity |
| :---: | :---: | :---: | :----: |
|  ---  |  ---  |  `0`  |  NONE  |
|  `0`  |  `0`  |  `1`  |  ODD   |
|  `0`  |  `1`  |  `1`  |  EVEN  |
|  `1`  |  `0`  |  `1`  |  MARK  |
|  `1`  |  `1`  |  `1`  | SPACE  |
```

```{table} UART RX FIFO trigger
:name: tab:uart_rx_trig

| FCR7  | FCR6  | Trigger Level (bytes) |
| :---: | :---: | :-------------------: |
|  `0`  |  `0`  |           1           |
|  `0`  |  `1`  |           4           |
|  `1`  |  `0`  |           8           |
|  `1`  |  `1`  |          14           |
```

```{table} UART divisors
:name: tab:uart_divisors

|   BPS   | Divisor |
| :-----: | :-----: |
|   300   |  5,244  |
|   600   |  2,622  |
|  1,200  |  1,311  |
|  1,800  |   874   |
|  2,000  |   786   |
|  2,400  |   655   |
|  3,600  |   437   |
|  4,800  |   327   |
|  9,600  |   163   |
| 19,200  |   81    |
| 38,400  |   40    |
| 57,600  |   27    |
| 115,200 |   13    |
```
