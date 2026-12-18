# Keyboard and mouse

The F256 provides a single PS/2 port for use with either a keyboard or a mouse. This port is accessed through five registers, which provide very simple access to a PS/2 device. The F256 does not have a full PS/2 controller, but instead provides mostly raw access to the data stream. It does make some attempt to translate set 2 scan codes to ASCII character code, although raw scan codes may be read instead. See {tableref}`ps2_reg` for details.

```{table} PS/2 port registers
:name: tab:ps2_reg
:class: cell-spans

| Address |  R/W  |    Name    |                 7                 |   6   |   5   |   4   |   3   |   2   |   1   |   0   |
| :-----: | :---: | :--------: | :-------------------------------: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `$D640` |  R/W  | `PS2_CTRL` |                ---                |   >   | MCLR  | KCLR  | M_WR  |  ---  | K_WR  |  ---  |
| `$D641` |  R/W  | `PS2_OUT`  |     Data to send to keyboard      |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D642` |   R   |  `KBD_IN`  | Data from the keyboard input FIFO |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D643` |   R   |  `MS_IN`   |  Data from the mouse input FIFO   |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D644` |   R   | `PS2_STAT` |               K_AK                | K_NK  | M_AK  | M_NK  |  ---  |   >   | MEMP  | KEMP  |
```

K_WR
: set to `1` then `0` to send a byte written on `PS2_OUT` to the keyboard

M_WR
: set to `1` then `0` to send a byte written on `PS2_OUT` to the mouse

KCLR
: set to `1` then `0` to clear the keyboard input FIFO queue.

MCLR
: set to `1` then `0` to clear the mouse input FIFO queue.

K_AK
: when `1`, the code sent to the keyboard has been acknowledged

K_NK
: when `1`, the code sent to the keyboard has resulted in an error

M_AK
: when `1`, the code sent to the mouse has been acknowledged

M_NK
: when `1`, the code sent to the mouse has resulted in an error

KEMP
: when `1`, the keyboard input FIFO is empty

MEMP
: when `1`, the mouse input FIFO is empty

## Mouse support

The F256 provides special support for a PS/2 mouse, including support for a hardware mouse pointer.

### Mouse pointer

The F256 provides for a grayscale hardware mouse pointer. The pointer is a 16 × 16 grayscale image of 256 levels. Each pixel of the image is a single byte. The bitmap data is stored in the address range `$CC00`--`$CFFF`.

The position of the mouse pointer is controlled in one of two ways. In the default approach (MODE = `0`), the system software will monitor mouse movements, determine the mouse position programmatically, and set the TinyVicky mouse position registers directly. In the legacy approach (MODE = `1`), the system software will receive the three byte PS/2 mouse data packet and set the TinyVicky mouse `PS2_BYTE` registers. In this legacy mode, TinyVicky will interpret the mouse packets and track the mouse position for the system. This approach is less work for the system software, but is less flexible.

```{table} Mouse pointer registers
:name: tab:mouse_reg
:class: cell-spans

| Address |  R/W  |      7       |   6   |   5   |   4   |   3   |   2   |   1   |   0   |
| :-----: | :---: | :----------: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `$D6E0` |   W   |     ---      |   >   |   >   |   >   |   >   |   >   | MODE  |  EN   |
| `$D6E2` |  RW   |      X7      |  X6   |  X5   |  X4   |  X3   |  X2   |  X1   |  X0   |
| `$D6E3` |  RW   |     X15      |  X14  |  X13  |  X12  |  X11  |  X10  |  X9   |  X8   |
| `$D6E4` |  RW   |      Y7      |  Y6   |  Y5   |  Y4   |  Y3   |  Y2   |  Y1   |  Y0   |
| `$D6E5` |  RW   |     Y15      |  Y14  |  Y13  |  Y12  |  Y11  |  Y10  |  Y9   |  Y8   |
| `$D6E6` |   W   | `PS2_BYTE_0` |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6E7` |   W   | `PS2_BYTE_1` |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6E8` |   W   | `PS2_BYTE_2` |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
```

EN
: if set (`1`), the mouse pointer is displayed. If clear (`0`), the mouse pointer is not displayed

MODE
: if clear (`0`), the mouse position is specified by setting the X and Y registers. If set (`1`), the program must pass along the 3 byte PS/2 mouse packet to the packet registers (this is a legacy mode).

X
: this is the X coordinate of the mouse and both readable and writable if MODE is clear (`0`)

Y
: this is the Y coordinate of the mouse and both readable and writable if MODE is clear (`0`)

`PS2_BYTE_0`
: the first byte of the PS/2 mouse message packet. Only used if MODE is set (`1`).

`PS2_BYTE_1`
: the second byte of the PS/2 mouse message packet. Only used if MODE is set (`1`).

`PS2_BYTE_2`
: the third byte of the PS/2 mouse message packet. Only used if MODE is set (`1`).

(sec:f256k_kbd)=
## F256k keyboard

```{note}
this section pertains to the F256k only.
```

The F256k includes a second WDC65C22 VIA chip at `$DB00` on I/O page 0 (see {chapref}`via` for details on the VIAs) which manages the keyboard input from the F256k's built-in keyboard. The F256K's keyboard is a matrix keyboard. Except for the RESTORE key, all keys on the keyboard are arranged in a matrix with the columns assigned to VIA1's PB pins and the rows assigned to VIA1's PA pins. VIA0's PB7 pin is also used for a column. See {figref}`f256k_matrix`.

```{figure} images/f256k_matrix.*
:name: fig:f256k_matrix
:scale: 90%

F256k keyboard matrix
```

The F256k keyboard includes three indicator RGB LEDs that can be set under program control. The three LEDs are for power, media access (SD and IEC), and the shift lock indicator. Each LED has three single byte registers to set the red, green, and blue component intensities for the desired colors. See {tableref}`f256k_kbd_leds`.

```{table} F256k keyboard LEDs
:name: tab:f256k_kbd_leds
:class: cell-spans

| Indicator | Address |  R/W  | Color |
| :-------: | :-----: | :---: | :---: |
|   Power   | `$D6A7` |   W   | Blue  |
|    ^^     | `$D6A8` |   W   | Green |
|    ^^     | `$D6A9` |   W   |  Red  |
|   Media   | `$D6AA` |   W   | Blue  |
|    ^^     | `$D6AB` |   W   | Green |
|    ^^     | `$D6AC` |   W   |  Red  |
|   Shift   | `$D6AD` |   W   | Blue  |
|    ^^     | `$D6AE` |   W   | Green |
|    ^^     | `$D6AF` |   W   |  Red  |
```
