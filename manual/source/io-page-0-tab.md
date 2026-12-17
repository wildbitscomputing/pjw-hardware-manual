::::{container} page-refs
```{tabularcolumns} |l|l|T|T|
```
:::{table} I/O Page 0 Addresses (`0xC000`--`0xD67F`)
:name: tab:io_page_0
:class: cell-spans

| Start | End | Purpose | Reference |
| :---: | :---: | --- | --- |
| `0xC000` | `0xC3FF` | Gamma Table Blue | {chapref}`vicky-misc`: {secref}`gamma` |
| `0xC400` | `0xC7FF` | Gamma Table Green | ^^ |
| `0xC800` | `0xCBFF` | Gamma Table Red | ^^ |
| `0xCC00` | `0xCFFF` | Reserved |  |
| `0xD000` | `0xD0FF` | VICKY Master Control Registers | {tableref}`vky_master_ctrl_reg` |
| `0xD100` | `0xD1FF` | VICKY Bitmap Control Registers | {tableref}`bm_registers` |
| `0xD200` | `0xD2FF` | VICKY Tile Control Registers | {tableref}`tilemap_reg` |
| `0xD300` | `0xD3FF` | Reserved |  |
| `0xD400` | `0xD4FF` | SID Left | {tableref}`sid_registers` |
| `0xD500` | `0xD57F` | SID Right | ^^ |
| `0xD580` | `0xD583` | OPL3 (F256k only) | {tableref}`opl3_registers` |
| `0xD600` | `0xD607` | PSG Left | {tableref}`psg_registers` |
| `0xD608` | `0xD60F` | PSG Left and Right | ^^ |
| `0xD610` | `0xD61F` | PSG Right | ^^ |
| `0xD620` | `0xD62F` | CODEC | {tableref}`codec_registers` |
| `0xD630` | `0xD63F` | UART | {tableref}`uart_reg` |
| `0xD640` | `0xD64F` | PS/2 Interface | {tableref}`ps2_reg` |
| `0xD650` | `0xD65F` | Timers | {tableref}`timer_reg` |
| `0xD660` | `0xD66F` | Interrupt Controller | {chapref}`interrupts` |
| `0xD670` | `0xD67F` | DIP Switch | {tableref}`dip_reg` |
:::
::::

::::{container} page-refs
```{tabularcolumns} |l|l|T|T|
```
:::{table} I/O Page 0 Addresses (`0xD680`--`0xDF13`)
:name: tab:io_page_0_1
:class: cell-spans

| Start | End | Purpose | Reference |
| :---: | :---: | --- | --- |
| `0xD680` | `0xD68F` | IEC Controller | {tableref}`via_reg` |
| `0xD690` | `0xD69F` | Real Time Clock | {tableref}`rtc_registers` |
| `0xD6A0` | `0xD6AF` | System Control Registers | {chapref}`sysctrl` |
| `0xD6A7` | `0xD6AF` | F256k LEDs (F256k only and write-only) | {tableref}`f256k_kbd_leds` |
| `0xD6B0` | `0xD6DF` | Reserved |  |
| `0xD6E0` | `0xD6EA` | Mouse Pointer Registers | {tableref}`mouse_reg` |
| `0xD6EB` | `0xD7EF` | PCB Version Register | {tableref}`machine_id_ver` |
| `0xD6EF` | `0xD7FF` | Reserved |  |
| `0xD800` | `0xD83F` | Text Foreground Color LUT | {tableref}`text_luts` |
| `0xD840` | `0xD87F` | Text Background Color LUT | ^^ |
| `0xD880` | `0xD8FF` | Reserved |  |
| `0xD900` | `0xDAFF` | VICKY Sprite Control Registers | {tableref}`sp_reg` |
| `0xDB00` | `0xDBFF` | Reserved |  |
| `0xDC00` | `0xDCFF` | 65C22 VIA Control Registers | {tableref}`via_reg` |
| `0xDD00` | `0xDDFF` | SD Card Controller | {tableref}`ps2_reg` |
| `0xDE00` | `0xDE1F` | Integer Math Coprocessor | {chapref}`math` |
| `0xDE20` | `0xDEFF` | Reserved |  |
| `0xDF00` | `0xDF13` | DMA Controller | {tableref}`dma_reg` |
:::
::::
