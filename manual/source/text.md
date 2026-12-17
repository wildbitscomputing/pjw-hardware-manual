# The Text Screen

The display on the F256 is managed by the video controller of the TinyVicky chip. The display controller provides four different engines for generating images on the screen:

- Text: an old school style text screen where the characters to display are stored in a text matrix, and the shape of those characters comes from font memory. Text mode characters are 8 pixels wide by 8 pixels high.
- Bitmap: a simple pixel image engine that can display a bitmap image covering the screen.
- Sprite: an engine to display small, movable sprites on the screen.
- Tile: an engine to display images on the screen made up of tiles from a tile set.

The bitmap, sprite, and tile engines are considered graphics modes. TinyVicky will let you display either text by itself, a mix of the graphics modes by themselves, or text overlaid on top of the graphics modes.

## Text Matrix

The memory for the characters to display on the screen is the text matrix, which is stored in I/O page 2. When this I/O page is swapped into the CPU address space, it appears at `0xC000`. Each byte of memory corresponds to a single character on the screen in left to right, top to bottom order. The byte at `0xC000` is the upper left corner of the screen, the byte at `0xC001` is the next character to the right, and so on. The number of bytes per line is set by the base resolution of the screen, but is generally 80. When a border is displayed, while that limits the number of characters displayed, the layout in memory remains the same.

The text screen has two core resolutions, tied to the refresh rate of the screen: 80 by 60 at 60 Hz, and 80 by 50 at 70 Hz. Beyond that, the character display may be made double width or double height, or both. This gives the following possible character displays: 80 × 60, 40 × 60, 80 × 30, 40 × 30, 80 × 50, 40 × 50, 80 × 25, and 40 × 25.

(ex:print-a)=
### Print an A to the Screen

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

## Text Color LUTs

Characters in TinyVicky text mode have two colors: the foreground and the background. The foreground and background colors are picked for each character out of two different palettes of 16 colors each. The colors in the palettes are picked from the full range of colors F256 can produce, which is more than 16 million colors. This is all managed through two color lookup tables (LUTs) provided by TinyVicky: a text foreground color LUT, and a text background color LUT.

The text LUTs are stored in I/O page 0. The foreground LUT starts at `0xD800`, and the background LUT starts at `0xD840`.

Each LUT is a list of 16 entries. Each entry is a set of four bytes: blue, green, red, and alpha (in that order). Each byte indicates how much of that primary color is present as a component of the actual color. The values range from `0` (none) to `255` (as much as possible). Currently, the alpha channel is not used and is there for future expansion.

```{table} Text Color Lookup Tables
:name: tab:text_luts

| Index | R/W | Foreground | Background | 0 | 1 | 2 | 3 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 0 | W | `0xD800` | `0xD840` | BLUE_0 | GREEN_0 | RED_0 | X |
| 1 | W | `0xD804` | `0xD844` | BLUE_1 | GREEN_1 | RED_1 | X |
| 2 | W | `0xD808` | `0xD848` | BLUE_2 | GREEN_2 | RED_2 | X |
| 3 | W | `0xD80C` | `0xD84C` | BLUE_3 | GREEN_3 | RED_3 | X |
| 4 | W | `0xD810` | `0xD850` | BLUE_4 | GREEN_4 | RED_4 | X |
| 5 | W | `0xD814` | `0xD854` | BLUE_5 | GREEN_5 | RED_5 | X |
| 6 | W | `0xD818` | `0xD858` | BLUE_6 | GREEN_6 | RED_6 | X |
| 7 | W | `0xD81C` | `0xD85C` | BLUE_7 | GREEN_7 | RED_7 | X |
| 8 | W | `0xD820` | `0xD860` | BLUE_8 | GREEN_8 | RED_8 | X |
| 9 | W | `0xD824` | `0xD864` | BLUE_9 | GREEN_9 | RED_9 | X |
| 10 | W | `0xD828` | `0xD868` | BLUE_10 | GREEN_10 | RED_10 | X |
| 11 | W | `0xD82C` | `0xD86C` | BLUE_11 | GREEN_11 | RED_11 | X |
| 12 | W | `0xD830` | `0xD870` | BLUE_12 | GREEN_12 | RED_12 | X |
| 13 | W | `0xD834` | `0xD874` | BLUE_13 | GREEN_13 | RED_13 | X |
| 14 | W | `0xD838` | `0xD878` | BLUE_14 | GREEN_14 | RED_14 | X |
| 15 | W | `0xD83C` | `0xD87C` | BLUE_15 | GREEN_15 | RED_15 | X |
```

## Color Matrix

The way that text color is selected for each character is through the color matrix. This section of memory is in I/O page 3 and starts at `0xC000` when page 3 is swapped into the CPU's address space. The layout is precisely the same as the text matrix (*e.g.* the character at `0xC123` in the text matrix has its color information at `0xC123` in the color matrix).

Each byte in the color matrix specifies two colors by providing an index into each of the two text LUTs. The most significant four bits is the number of the foreground color to use. The number of the least significant four bits is the number of the background color to use.

Let's say the color value at `0xC123` is `0x45`. This means that the foreground color of the character is color `4` from the text foreground LUT, which starts at `0xD810` (`0xD800 + 4 * 4`), and the background color of the character is `5` from the text background LUT, which starts at `0xD854` (`0xD840 + 4 * 5`). If the bytes at `0xD810` are `0x00`, `0x80`, `0x80`, that means the foreground will be a medium yellow. If the bytes at `0xD854` are `0xFF`, `0x00`, `0x00`, that means the background will be blue.

(ex:color-a)=
### Make That "A" Yellow on Blue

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

## Entering Text Mode

Whether text mode is being displayed (and in what resolution) is controlled by the VICKY Master Control Registers (see table {numref}`%s <tab:vky_master_ctrl_reg>`). For now, we're going to ignore most of the bits, which are used by other display modes. For text mode, we really only care about the TEXT bit, which needs to be set to turn on the text display. The resolution is controlled by DBL_Y, DBL_X, and CLK_70. If we set `0xD000` to `0x01` and `0xD001` to `0x00`, that will put us into text mode at 80 × 60.

```{table} VICKY Master Control Registers
:name: tab:vky_master_ctrl_reg
:class: cell-spans

| Address | R/W | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0xD000` | R/W | X | GAMMA | SPRITE | TILE | BITMAP | GRAPH | OVRLY | TEXT |
| `0xD001` | R/W | --- | > | FON_SET | FON_OVLY | MON_SLP | DBL_Y | DBL_X | CLK_70 |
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
## Text Fonts

Character shapes (or "glyphs," if you prefer) are defined in font memory, which is in I/O page 1 and starts at `0xC000`. TinyVicky provides for two font sets, and which one is used for text mode is controlled by the FON_SET bit in the Vicky Master Control Register. Only one will be in use at any given time in normal operation. Font set 0 is from `0xC000` through `0xC7FF`. Font set 1 is from `0xC800` through `0xCFFF`.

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
  - `0x1F`
* - □
  - □
  - ■
  - ■
  - □
  - □
  - □
  - □
  - `0x30`
* - □
  - □
  - ■
  - ■
  - □
  - □
  - □
  - □
  - `0x30`
* - □
  - ■
  - ■
  - ■
  - ■
  - ■
  - □
  - □
  - `0x7C`
* - □
  - ■
  - ■
  - □
  - □
  - □
  - □
  - □
  - `0x60`
* - ■
  - ■
  - □
  - □
  - □
  - □
  - □
  - □
  - `0xC0`
* - ■
  - ■
  - □
  - □
  - □
  - □
  - □
  - □
  - `0xC0`
```

The glyph to display would be defined by the eight byte sequence `0x1F`, `0x30`, `0x30`, `0x7C`, `0x60`, `0xC0`, `0xC0`. We would store that sequence in I/O page 0, starting at `0xC000` (`0x1F`), through `0xC007` (`0xC0`). After that was set, any time the byte `0x00` is written to screen memory, the glyph "F" would be displayed in that position.

## Text Cursor

F256 has a text mode cursor. The text mode cursor is implemented as a character which is displayed in a (*x*, *y*) position on the screen, visually replacing the character ordinarily at that position. It may be displayed continuously, or it may flash at one of four rates. When flashing, that position in the text screen will alternate between the text cursor and the character at that position in the text matrix. The color for the text cursor comes from the color for the position on the screen as specified in the color matrix. In other words, the text cursor does not have its own color. The text cursor registers are located in I/O bank 0.

```{table} Text Cursor Registers
:name: tab:txt_crsr_reg
:class: cell-spans

| Address | R/W | Name | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0xD010` | R/W | `CCR` | --- | > | > | > | FLASH_DIS | RATE | > | ENABLE |
| `0xD012` | R/W | `CCH` | Cursor character | > | > | > | > | > | > | > |
| `0xD014` | R/W | `CURX` | X7 | X6 | X5 | X4 | X3 | X2 | X1 | X0 |
| `0xD015` | R/W | ^^ | X15 | X14 | X13 | X12 | X11 | X10 | X9 | X8 |
| `0xD016` | R/W | `CURY` | Y7 | Y6 | Y5 | Y4 | Y3 | Y2 | Y1 | Y0 |
| `0xD017` | R/W | ^^ | Y15 | Y14 | Y13 | Y12 | Y11 | Y10 | Y9 | Y8 |
```

ENABLE
: if this flag is set (`1`), the cursor is enabled

FLASH_DIS
: if this flag is set (`1`), the cursor will not flash. If clear (`0`), it will flash.

RATE
: these two bits set the rate at which the cursor flashes (see table {numref}`%s <tab:txt_crsr_rates>`)

`CCH`
: the character code for the cursor character to display

`CURX`
: the column number (16-bit) for the cursor

`CURY`
: the row number (16-bit) for the cursor

```{table} Text Cursor Flash Rates
:name: tab:txt_crsr_rates

| RATE1 | RATE0 | Rate |
| :---: | :---: | :---: |
| `0` | `0` | 1s |
| `0` | `1` | 1/2s |
| `1` | `0` | 1/4s |
| `1` | `1` | 1/5s |
```
