# IEC serial port

The F256 has an IEC serial port included (this is the Commodore serial port variation of the IEEE-488 interface). There are two registers supporting the IEC port. There is a read-only register that shows the current state of the individual lines on the serial bus, and there is a read/write register that can be used to control the various lines as well as how IEC interrupts are handled.

```{table} IEC registers
:name: tab:iec_reg
:class: cell-spans

| Address |  R/W  |  Name   |   7   |   6   |   5    |   4   |   3   |   2   |   1   |   0   |
| :-----: | :---: | :-----: | :---: | :---: | :----: | :---: | :---: | :---: | :---: | :---: |
| `$D680` |   R   | `IEC_I` | SRQ_i |  ---  |   >    | ATN_i |  ---  |   >   | CLK_i | DAT_i |
| `$D681` |  R/W  | `IEC_O` | SRQ_o | RST_o | NMI_EN | ATN_o |  ---  |   >   | CLK_o | DAT_o |
```

DAT_i
: Reflects the current state of the DATA line on the IEC bus.

CLK_i
: Reflects the current state of the CLK line on the IEC bus.

ATN_i
: Reflects the current state of the ATN line on the IEC bus.

SRQ_i
: Reflects the current state of the SREQ line on the IEC bus.

DAT_o
: Sets the DATA line on the IEC bus.

CLK_o
: Sets the CLK line on the IEC bus.

ATN_o
: Sets the ATN line on the IEC bus.

SRQ_o
: Sets the SREQ line on the IEC bus.

RST_o
: Resets the IEC bus (and any installed SIDs on the F256jr).

NMI_EN
: If set (`1`), the IEC interrupts will trigger an NMI interrupt. If clear (`0`), the IEC interrupts will trigger an IRQ interrupt.
