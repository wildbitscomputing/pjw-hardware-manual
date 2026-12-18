(sec:bitmaps)=
## Bitmaps

TinyVicky allows for three full screen bitmaps to be displayed at once. These bitmaps are either 320 × 200 or 320 × 240, depending on the value of the CLK_70 bit of the master control register. A bitmap's pixel data contains either 64,000 bytes, or 76,800 bytes of data. In both cases, the pixel data is arranged from left to right and top to bottom. The first 320 bytes are the pixels of the first line (with the first pixel being the left-most). The second 320 bytes are the second line, and so on. Additionally, the bitmaps can independently use any of the four graphics CLUTs to specify the colors for those indexes. TinyVicky provides registers for each bitmap set the CLUT and the address of the bitmap:

```{table} Bitmap registers
:name: tab:bm_registers
:class: cell-spans

| Address |  R/W  | Bitmap |   7   |   6   |   5   |   4   |   3   |   2   |   1   |   0    |
| :-----: | :---: | :----: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :----: |
| `$D100` |  R/W  |   0    |  ---  |   >   |   >   |   >   |   >   | CLUT  |   >   | ENABLE |
| `$D101` |  R/W  |   ^^   |  AD7  |  AD6  |  AD5  |  AD4  |  AD3  |  AD2  |  AD1  |  AD0   |
| `$D102` |  R/W  |   ^^   | AD15  | AD14  | AD13  | AD12  | AD11  | AD10  |  AD9  |  AD8   |
| `$D103` |  R/W  |   ^^   |  ---  |   >   |   >   |   >   |   >   | AD18  | AD17  |  AD16  |
| `$D108` |  R/W  |   1    |  ---  |   >   |   >   |   >   |   >   | CLUT  |   >   | ENABLE |
| `$D109` |  R/W  |   ^^   |  AD7  |  AD6  |  AD5  |  AD4  |  AD3  |  AD2  |  AD1  |  AD0   |
| `$D10A` |  R/W  |   ^^   | AD15  | AD14  | AD13  | AD12  | AD11  | AD10  |  AD9  |  AD8   |
| `$D10B` |  R/W  |   ^^   |  ---  |   >   |   >   |   >   |   >   | AD18  | AD17  |  AD16  |
| `$D110` |  R/W  |   2    |  ---  |   >   |   >   |   >   |   >   | CLUT  |   >   | ENABLE |
| `$D111` |  R/W  |   ^^   |  AD7  |  AD6  |  AD5  |  AD4  |  AD3  |  AD2  |  AD1  |  AD0   |
| `$D112` |  R/W  |   ^^   | AD15  | AD14  | AD13  | AD12  | AD11  | AD10  |  AD9  |  AD8   |
| `$D113` |  R/W  |   ^^   |  ---  |   >   |   >   |   >   |   >   | AD18  | AD17  |  AD16  |
```

ENABLE
: if set and both graphics and bitmaps are enabled in the Vicky Master Control Register (see {tableref}`vky_master_ctrl_reg`), then this bitmap will be displayed.

CLUT
: sets the graphics color lookup table to be used for this bitmap

AD
: give the address of the first byte of the pixel data within the 512KB system RAM. Note that this address is relative to the system bus of 21 bits and is not based on the CPU's addressing.

To set up and display a bitmap, the following things need to be done. The order is not terribly important, although updates to the bitmap's pixel data after the bitmap is displaying will be visible. That could be desirable, depending on what the program is doing.

1. Enable bitmap graphics in the TinyVicky Master Control Register (see {tableref}`vky_master_ctrl_reg`). This means you need to set both the GRAPH and BITMAP bits and either clear TEXT or set the OVRLY to display text and bitmap together.

2. Set up the pixel data for the bitmap somewhere in the first 512KB of RAM.

3. Set the address of the bitmap's pixel data in the AD field.

4. Assign the bitmap to a layer using the layer control registers (see {tableref}`bm_tm_layers`).

5. Set the bitmap's CLUT and ENABLE bit in its control register.

(ex:bitmap)=
### Display a bitmap

This example will build on the previous examples of setting up the CLUT and display a gradient on the screen. First, it needs to turn on the bitmap graphics:

```64tass
            MMU_MEM_CTRL = $0000            ; MMU Memory Control Register
            MMU_IO_CTRL = $0001             ; MMU I/O Control Register
            VKY_MSTR_CTRL_0 = $D000         ; Vicky Master Control Register 0
            VKY_MSTR_CTRL_1 = $D001         ; Vicky Master Control Register 1
            VKY_BM0_CTRL = $D100            ; Bitmap #0 Control Register
            VKY_BM0_ADDR_L = $D101          ; Bitmap #0 Address bits 7..0
            VKY_BM0_ADDR_M = $D102          ; Bitmap #0 Address bits 15..8
            VKY_BM0_ADDR_H = $D103          ; Bitmap #0 Address bits 17..16

            bitmap_base = $10000            ; The base address of our bitmap

            stz MMU_IO_CTRL     ; Go back to I/O page #0

            lda #$0C            ; enable GRAPHICS and BITMAP. Disable TEXT
            sta VKY_MSTR_CTRL_0 ; Save that to VICKY master control register 0
            stz VKY_MSTR_CTRL_1 ; Make sure we're just in 320x240 mode
```

Next, it needs to set up the bitmap: setting the address, CLUT, and enabling the bitmap:

```64tass
            ;
            ; Turn on bitmap #0
            ;

            stz VKY_BM1_CTRL    ; Make sure bitmap 1 is turned off

            lda #$01            ; Use graphics LUT #0, and enable bitmap
            sta VKY_BM0_CTRL

            lda #<bitmap_base   ; Set the low byte of the bitmap's address
            sta VKY_BM0_ADDR_L
            lda #>bitmap_base   ; Set the middle byte of the bitmap's address
            sta VKY_BM0_ADDR_M
            lda #`bitmap_base   ; Set the upper two bits of the address
            and #$03
            sta VKY_BM0_ADDR_H
```

Now, the code needs to create the pixel data for the gradient in memory. This is a bit tricky on the F256, because the program is using the larger 320 × 240 screen, which requires more than 64 KB of memory. In order to write to the entire bitmap, the program will have to work with the MMU to switch memory banks to access the whole bitmap. The program will use bank 1 (`$2000` -- `$3FFF`) as its window into the bitmap, which will start at `$10000`. It will walk through the memory byte-by-byte, setting each pixel's color based on what line it is on (tracked in a `line` variable). Once it has written a bank's worth of pixels (8 KB), it will increment the bank number and update the MMU register. Once it has written 240 lines, it will finish.

In the following code, `bm_bank` and `line` are byte variables, and `pointer` and `column` are two-byte variables in zero page (although really only `pointer` has to be there).

```64tass
            ; Set the line number to 0
            stz line

            ; Calculate the bank number for the bitmap
            lda #(bitmap_base >> 13)
            sta bm_bank

bank_loop:  stz pointer         ; Set the pointer to start of the current bank
            lda #$20
            sta pointer+1

            ; Set the column to 0
            stz column
            stz column+1

            ; Alter the LUT entries for $2000 -> $bfff

            lda #$80            ; Turn on editing of MMU LUT #0, and use #0
            sta MMU_MEM_CTRL

            lda bm_bank
            sta MMU_MEM_BANK_1  ; Set the bank we will map to $2000 - $3fff

            stz MMU_MEM_CTRL    ; Turn off editing of MMU LUT #0

            ; Fill the line with the color..

loop2:      lda line            ; The line number is the color of the line
            sta (pointer)

inc_column: inc column          ; Increment the column number
            bne chk_col
            inc column+1

chk_col:    lda column          ; Check to see if we have finished the row
            cmp #<320
            bne inc_point
            lda column+1
            cmp #>320
            bne inc_point

            lda line            ; If so, increment the line number
            inc a
            sta line
            cmp #240            ; If line = 240, we're done
            beq done

            stz column          ; Set the column to 0
            stz column+1

inc_point:  inc pointer         ; Increment pointer
            bne loop2           ; If < $4000, keep looping
            inc pointer+1
            lda pointer+1
            cmp #$40
            bne loop2

            inc bm_bank         ; Move to the next bank
            bra bank_loop       ; And start filling it

done:       nop                 ; Lock up here
            bra done
```
