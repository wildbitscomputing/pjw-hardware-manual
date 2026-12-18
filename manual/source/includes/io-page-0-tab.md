::::{container} page-refs
```{tabularcolumns} |l|l|T|T|
```
:::{table} I/O page 0 addresses (`$C000`--`$D67F`)
:name: tab:io_page_0
:class: cell-spans

|  Start  |   End   | Purpose                        | Reference                              |
| :-----: | :-----: | ------------------------------ | -------------------------------------- |
| `$C000` | `$C3FF` | Gamma Table Blue               | {chapref}`vicky-misc`: {secref}`gamma` |
| `$C400` | `$C7FF` | Gamma Table Green              | ^^                                     |
| `$C800` | `$CBFF` | Gamma Table Red                | ^^                                     |
| `$CC00` | `$CFFF` | Reserved                       |                                        |
| `$D000` | `$D0FF` | VICKY Master Control Registers | {tableref}`vky_master_ctrl_reg`        |
| `$D100` | `$D1FF` | VICKY Bitmap Control Registers | {tableref}`bm_registers`               |
| `$D200` | `$D2FF` | VICKY Tile Control Registers   | {tableref}`tilemap_reg`                |
| `$D300` | `$D3FF` | Reserved                       |                                        |
| `$D400` | `$D4FF` | SID Left                       | {tableref}`sid_registers`              |
| `$D500` | `$D57F` | SID Right                      | ^^                                     |
| `$D580` | `$D583` | OPL3 (F256k only)              | {tableref}`opl3_registers`             |
| `$D600` | `$D607` | PSG Left                       | {tableref}`psg_registers`              |
| `$D608` | `$D60F` | PSG Left and Right             | ^^                                     |
| `$D610` | `$D61F` | PSG Right                      | ^^                                     |
| `$D620` | `$D62F` | CODEC                          | {tableref}`codec_registers`            |
| `$D630` | `$D63F` | UART                           | {tableref}`uart_reg`                   |
| `$D640` | `$D64F` | PS/2 Interface                 | {tableref}`ps2_reg`                    |
| `$D650` | `$D65F` | Timers                         | {tableref}`timer_reg`                  |
| `$D660` | `$D66F` | Interrupt Controller           | {chapref}`interrupts`                  |
| `$D670` | `$D67F` | DIP Switch                     | {tableref}`dip_reg`                    |
:::
::::

::::{container} page-refs
```{tabularcolumns} |l|l|T|T|
```
:::{table} I/O page 0 addresses (`$D680`--`$DF13`)
:name: tab:io_page_0_1
:class: cell-spans

|  Start  |   End   | Purpose                                | Reference                  |
| :-----: | :-----: | -------------------------------------- | -------------------------- |
| `$D680` | `$D68F` | IEC Controller                         | {tableref}`via_reg`        |
| `$D690` | `$D69F` | Real Time Clock                        | {tableref}`rtc_registers`  |
| `$D6A0` | `$D6AF` | System Control Registers               | {chapref}`sysctrl`         |
| `$D6A7` | `$D6AF` | F256k LEDs (F256k only and write-only) | {tableref}`f256k_kbd_leds` |
| `$D6B0` | `$D6DF` | Reserved                               |                            |
| `$D6E0` | `$D6EA` | Mouse Pointer Registers                | {tableref}`mouse_reg`      |
| `$D6EB` | `$D7EF` | PCB Version Register                   | {tableref}`machine_id_ver` |
| `$D6EF` | `$D7FF` | Reserved                               |                            |
| `$D800` | `$D83F` | Text Foreground Color LUT              | {tableref}`text_luts`      |
| `$D840` | `$D87F` | Text Background Color LUT              | ^^                         |
| `$D880` | `$D8FF` | Reserved                               |                            |
| `$D900` | `$DAFF` | VICKY Sprite Control Registers         | {tableref}`sp_reg`         |
| `$DB00` | `$DBFF` | Reserved                               |                            |
| `$DC00` | `$DCFF` | 65C22 VIA Control Registers            | {tableref}`via_reg`        |
| `$DD00` | `$DDFF` | SD Card Controller                     | {tableref}`ps2_reg`        |
| `$DE00` | `$DE1F` | Integer Math Coprocessor               | {chapref}`math`            |
| `$DE20` | `$DEFF` | Reserved                               |                            |
| `$DF00` | `$DF13` | DMA Controller                         | {tableref}`dma_reg`        |
:::
::::
