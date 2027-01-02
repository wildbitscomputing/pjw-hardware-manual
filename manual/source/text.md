# The text screen

When a program running on a Wildbits machine needs to display something on the screen, it doesn't draw it directly. Instead, it writes data to memory and registers in the machine's video circuitry, called TinyVicky. TinyVicky reads and interprets that data continuously, 60 or 70 times a second, to build the picture you see. To update the screen, you update the memory and registers that TinyVicky reads.

TinyVicky offers us four different ways of putting objects on the screen:

- Text: a matrix of characters, very much like a classic computer terminal. You store a code for each character, and TinyVicky draws its shape from a font.
- Bitmaps: full-screen pictures, with one byte for each pixel.
- Tiles: a large, scrollable picture assembled from a set of small square images, like a mosaic.
- Sprites: small images that can move anywhere on the screen, independently of each other and of the bitmaps and tiles.

Bitmaps, tiles and sprites together make up the graphics. You can show text by itself, graphics by themselves or text on top of graphics. This chapter covers text. Graphics have chapters of their own, starting with {chapref}`graphics`.

TinyVicky can read text from two places: a dedicated I/O bank (see {secref}`io_banks` in {chapref}`memory`) or ordinary RAM. We'll start with text in the I/O bank, which uses 8 × 8 character shapes. Later we'll look at text in RAM, or MemText, which has its own fonts and color palettes.

## Text matrix

The *text matrix* is a contiguous block of memory used to store the codes of characters displayed on the screen. Each byte in the text matrix corresponds to a single character in left-to-right, top-to-bottom order. The text matrix is stored in I/O bank 2 (see {tableref}`io_banks`). When this I/O bank is swapped into the CPU's address space, it appears at `$C000`. The byte at `$C000` holds the character in the upper-left corner, the byte at `$C001` holds the next character to the right, and so on.

The text screen has two base resolutions, tied to the refresh rate of the screen, 80 × 60 at 60 Hz and 80 × 50 at 70 Hz. By setting DBL_X and DBL_Y in `VKY_MSTR_CTRL_1` (see {tableref}`vky_master_ctrl_reg`), you can make the characters render twice as wide, twice as high or both. Doing so halves the number of columns, rows or both. {tableref}`text_grids` lists the eight resulting resolutions.

```{table} Text resolutions
:name: tab:text_grids
:class: cell-spans

| Refresh rate | Resolution | >       | >            | >             |
| ------------ | ---------- | ------- | ------------ | ------------- |
| ^^           | Standard   | Double  | Double width | Double height |
| ------------ | ---------- | ------- | ------------ | ------------- |
| 60 Hz        | 80 × 60    | 40 × 30 | 40 × 60      | 80 × 30       |
| 70 Hz        | 80 × 50    | 40 × 25 | 40 × 50      | 80 × 25       |
```

Each row takes 80 bytes with normal-width characters, or 40 bytes with double-width characters. To find a character's address, count its row and column from zero. Multiply its row number by the number of bytes per row, then add the column number. For example, at 80 columns, the fifth character on the second row (row 1, column 4) is 84 bytes past `$C000`, at `$C054`.

If the border is on (see {secref}`border` in {chapref}`vicky-misc`), it hides the characters at the right and bottom edges of the screen but doesn't change the text matrix's layout.

(ex:print-a)=
### Print an A to the screen

```64tass
    lda $0001       ; Save the current MMU setting
    pha

    lda #$02        ; Swap I/O Page 2 into bank 6
    sta $0001

    lda #'A'        ; Write 'A' to the upper left corner
    sta $C000

    pla             ; Restore the old MMU setting
    sta $0001
```

Note: this example does not set the font or the color, so depending on how your F256 is initialized, you may not see an actual "A" on the screen.

## Text color LUTs

Characters in TinyVicky text mode have two colors: the foreground and the background. The foreground and background colors are picked for each character out of two different palettes of 16 colors each. The colors in the palettes are picked from the full range of colors F256 can produce, which is more than 16 million colors. This is all managed through two color lookup tables (LUTs) provided by TinyVicky: a text foreground color LUT, and a text background color LUT.

The text LUTs are stored in I/O page 0. The foreground LUT starts at `$D800`, and the background LUT starts at `$D840`.

Each LUT is a list of 16 entries. Each entry is a set of four bytes: blue, green, red, and alpha (in that order). Each byte indicates how much of that primary color is present as a component of the actual color. The values range from `0` (none) to `255` (as much as possible). Currently, the alpha channel is not used and is there for future expansion.

```{table} Text color lookup tables
:name: tab:text_luts

| Index |  R/W  | Foreground | Background |    0    |    1     |   2    |   3   |
| :---: | :---: | :--------: | :--------: | :-----: | :------: | :----: | :---: |
|   0   |   W   |  `$D800`   |  `$D840`   | BLUE_0  | GREEN_0  | RED_0  |   X   |
|   1   |   W   |  `$D804`   |  `$D844`   | BLUE_1  | GREEN_1  | RED_1  |   X   |
|   2   |   W   |  `$D808`   |  `$D848`   | BLUE_2  | GREEN_2  | RED_2  |   X   |
|   3   |   W   |  `$D80C`   |  `$D84C`   | BLUE_3  | GREEN_3  | RED_3  |   X   |
|   4   |   W   |  `$D810`   |  `$D850`   | BLUE_4  | GREEN_4  | RED_4  |   X   |
|   5   |   W   |  `$D814`   |  `$D854`   | BLUE_5  | GREEN_5  | RED_5  |   X   |
|   6   |   W   |  `$D818`   |  `$D858`   | BLUE_6  | GREEN_6  | RED_6  |   X   |
|   7   |   W   |  `$D81C`   |  `$D85C`   | BLUE_7  | GREEN_7  | RED_7  |   X   |
|   8   |   W   |  `$D820`   |  `$D860`   | BLUE_8  | GREEN_8  | RED_8  |   X   |
|   9   |   W   |  `$D824`   |  `$D864`   | BLUE_9  | GREEN_9  | RED_9  |   X   |
|  10   |   W   |  `$D828`   |  `$D868`   | BLUE_10 | GREEN_10 | RED_10 |   X   |
|  11   |   W   |  `$D82C`   |  `$D86C`   | BLUE_11 | GREEN_11 | RED_11 |   X   |
|  12   |   W   |  `$D830`   |  `$D870`   | BLUE_12 | GREEN_12 | RED_12 |   X   |
|  13   |   W   |  `$D834`   |  `$D874`   | BLUE_13 | GREEN_13 | RED_13 |   X   |
|  14   |   W   |  `$D838`   |  `$D878`   | BLUE_14 | GREEN_14 | RED_14 |   X   |
|  15   |   W   |  `$D83C`   |  `$D87C`   | BLUE_15 | GREEN_15 | RED_15 |   X   |
```

## Color matrix

The way that text color is selected for each character is through the color matrix. This section of memory is in I/O page 3 and starts at `$C000` when page 3 is swapped into the CPU's address space. The layout is precisely the same as the text matrix (*e.g.* the character at `$C123` in the text matrix has its color information at `$C123` in the color matrix).

Each byte in the color matrix specifies two colors by providing an index into each of the two text LUTs. The most significant four bits is the number of the foreground color to use. The number of the least significant four bits is the number of the background color to use.

Let's say the color value at `$C123` is `$45`. This means that the foreground color of the character is color `4` from the text foreground LUT, which starts at `$D810` (`$D800 + 4 * 4`), and the background color of the character is `5` from the text background LUT, which starts at `$D854` (`$D840 + 4 * 5`). If the bytes at `$D810` are `$00`, `$80`, `$80`, that means the foreground will be a medium yellow. If the bytes at `$D854` are `$FF`, `$00`, `$00`, that means the background will be blue.

(ex:color-a)=
### Make that "A" yellow on blue

```64tass
    lda $0001       ; Save the MMU state
    pha

    stz $0001       ; Switch in I/O Page #0

    stz $D810       ; Set foreground #4 to medium yellow
    lda #$80
    sta $D811
    sta $D812

    lda #$FF        ; Set background #5 to blue
    sta $D854
    stz $D855
    stz $D856

    lda #$03        ; Switch to I/O page #3 (color matrix)
    sta $0001

    lda #$45        ; Color will be foreground=4, background=5
    sta $C000

    pla             ; Restore the MMU state
    sta $0001
```

## Entering text mode

Whether text mode is being displayed (and in what resolution) is controlled by the VICKY Master Control Registers (see {tableref}`vky_master_ctrl_reg`). For now, we're going to ignore most of the bits, which are used by other display modes. For text mode, we really only care about the TEXT bit, which needs to be set to turn on the text display. The resolution is controlled by DBL_Y, DBL_X, and CLK_70. If we set `$D000` to `$01` and `$D001` to `$00`, that will put us into text mode at 80 × 60.

```{table} VICKY master control registers
:name: tab:vky_master_ctrl_reg
:class: cell-spans

| Address |  R/W  |   7   |   6   |    5    |    4     |    3    |   2   |   1   |   0    |
| :-----: | :---: | :---: | :---: | :-----: | :------: | :-----: | :---: | :---: | :----: |
| `$D000` |  R/W  |   X   | GAMMA | SPRITE  |   TILE   | BITMAP  | GRAPH | OVRLY |  TEXT  |
| `$D001` |  R/W  |  ---  |   >   | FON_SET | FON_OVLY | MON_SLP | DBL_Y | DBL_X | CLK_70 |
```

TEXT
: if set (`1`), text mode display is enabled

OVRLY
: if set, text will be overlaid on graphics

GRAPH
: if set, one or more of the graphics modes may be used

BITMAP
: if set (and GRAPHICS is set), bitmap graphics may be displayed

TILE
: if set (and GRAPHICS is set), tile graphics may be displayed

SPRITE
: if set (and GRAPHICS is set), sprite graphics may be displayed

GAMMA
: if set, gamma correction is enabled

CLK_70
: if set, the video refresh will be set to 70 Hz mode (640x400 text resolution, 320x200 graphics). If clear,
  the video refresh will be set to 60 Hz (640x480 text resolution, 320x240 graphics).

DBL_X
: if set, text mode characters will be twice as wide

DBL_Y
: if set, text mode characters will be twice as high

MON_SLP
: if set, the monitor SYNC signal will be turned off, putting the monitor to sleep

FON_OVLY
: if clear (`0`), only the text foreground color will be displayed when text overlays graphics (all background colors will be completely transparent). If set (`1`), both foreground and background colors will be displayed, except that background color `0` will be transparent.

FON_SET
: if set (`1`), the text font displayed will be font set 1. If clear (`0`), the text font displayed will be font set 0.

(sec:text_font)=
## Text fonts

Character shapes (or "glyphs," if you prefer) are defined in font memory, which is in I/O page 1 and starts at `$C000`. TinyVicky provides for two font sets, and which one is used for text mode is controlled by the FON_SET bit in the Vicky Master Control Register. Only one will be in use at any given time in normal operation. Font set 0 is from `$C000` through `$C7FF`. Font set 1 is from `$C800` through `$CFFF`.

The F256 treats each character as a square of pixels, 8 pixels on a side. A pixel may be either in the foreground color for the character or in the background color for the character. The way this is managed is that each character has a sequence of eight bytes in the font memory. Each byte represents a row in the character, and each bit represents a pixel in the row (■ for foreground, □ for background).

As an example, let's say we wanted to have a fancy "F" for character 0:

```{list-table} A sample character
:name: tab:text_font
:header-rows: 0

* - □
  - □
  - □
  - ■
  - ■
  - ■
  - ■
  - ■
  - `$1F`
* - □
  - □
  - ■
  - ■
  - □
  - □
  - □
  - □
  - `$30`
* - □
  - □
  - ■
  - ■
  - □
  - □
  - □
  - □
  - `$30`
* - □
  - ■
  - ■
  - ■
  - ■
  - ■
  - □
  - □
  - `$7C`
* - □
  - ■
  - ■
  - □
  - □
  - □
  - □
  - □
  - `$60`
* - ■
  - ■
  - □
  - □
  - □
  - □
  - □
  - □
  - `$C0`
* - ■
  - ■
  - □
  - □
  - □
  - □
  - □
  - □
  - `$C0`
```

The glyph to display would be defined by the eight byte sequence `$1F`, `$30`, `$30`, `$7C`, `$60`, `$C0`, `$C0`. We would store that sequence in I/O page 0, starting at `$C000` (`$1F`), through `$C007` (`$C0`). After that was set, any time the byte `$00` is written to screen memory, the glyph "F" would be displayed in that position.

## Text cursor

F256 has a text mode cursor. The text mode cursor is implemented as a character which is displayed in a (*x*, *y*) position on the screen, visually replacing the character ordinarily at that position. It may be displayed continuously, or it may flash at one of four rates. When flashing, that position in the text screen will alternate between the text cursor and the character at that position in the text matrix. The color for the text cursor comes from the color for the position on the screen as specified in the color matrix. In other words, the text cursor does not have its own color. The text cursor registers are located in I/O bank 0.

```{table} Text cursor registers
:name: tab:txt_crsr_reg
:class: cell-spans

| Address |  R/W  |  Name  |        7         |   6   |   5   |   4   |     3     |   2   |   1   |   0    |
| :-----: | :---: | :----: | :--------------: | :---: | :---: | :---: | :-------: | :---: | :---: | :----: |
| `$D010` |  R/W  | `CCR`  |       ---        |   >   |   >   |   >   | FLASH_DIS | RATE  |   >   | ENABLE |
| `$D012` |  R/W  | `CCH`  | Cursor character |   >   |   >   |   >   |     >     |   >   |   >   |   >    |
| `$D014` |  R/W  | `CURX` |        X7        |  X6   |  X5   |  X4   |    X3     |  X2   |  X1   |   X0   |
| `$D015` |  R/W  |   ^^   |       X15        |  X14  |  X13  |  X12  |    X11    |  X10  |  X9   |   X8   |
| `$D016` |  R/W  | `CURY` |        Y7        |  Y6   |  Y5   |  Y4   |    Y3     |  Y2   |  Y1   |   Y0   |
| `$D017` |  R/W  |   ^^   |       Y15        |  Y14  |  Y13  |  Y12  |    Y11    |  Y10  |  Y9   |   Y8   |
```

ENABLE
: if this flag is set (`1`), the cursor is enabled

FLASH_DIS
: if this flag is set (`1`), the cursor will not flash. If clear (`0`), it will flash.

RATE
: these two bits set the rate at which the cursor flashes (see {tableref}`txt_crsr_rates`)

`CCH`
: the character code for the cursor character to display

`CURX`
: the column number (16-bit) for the cursor

`CURY`
: the row number (16-bit) for the cursor

```{table} Text cursor flash rates
:name: tab:txt_crsr_rates

| RATE1 | RATE0 | Rate  |
| :---: | :---: | :---: |
|  `0`  |  `0`  |  1s   |
|  `0`  |  `1`  | 1/2s  |
|  `1`  |  `0`  | 1/4s  |
|  `1`  |  `1`  | 1/5s  |
```
