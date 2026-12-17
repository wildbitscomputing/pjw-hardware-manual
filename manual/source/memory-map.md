# Memory Maps

```{table} System Memory Map for the F256
:name: tab:sys_mem_map
:class: cell-spans

| Address | Purpose |
| :---: | --- |
| `0x000000` | System RAM for programs, data, and graphics (512 KB) |
| `0x07FFFF` | ^^ |
| `0x080000` | Flash memory (512 KB) |
| `0x0FFFFF` | ^^ |
| `0x100000` | Expansion RAM for programs, and data (256 KB) |
| `0x13FFFF` | ^^ |
| `0x140000` | Reserved |
| `0x1FFFFF` | ^^ |
```

```{table} CPU Memory Map for the F256 (Banks 0--3)
:name: tab:cpu_mem_map
:class: cell-spans

| Bank | Address | Purpose |
| :---: | :---: | --- |
| 0 | `0x0000` | MMU Memory Control Register |
| ^^ | `0x0001` | MMU I/O Control Register |
| ^^ | `0x0002` | RAM or Flash |
| ^^ | `0x0007` | ^^ |
| ^^ | `0x0008` | RAM, Flash, or MMU LUT Registers |
| ^^ | `0x000F` | ^^ |
| ^^ | `0x0010` | 65C02 Page Zero |
| ^^ | `0x00FF` | ^^ |
| ^^ | `0x0100` | 65C02 Stack |
| ^^ | `0x01FF` | ^^ |
|  | `0x0200` | RAM or Flash |
|  | `0x1FFF` | ^^ |
| 1 | `0x2000` | RAM or Flash |
| ^^ | `0x3FFF` | ^^ |
| 2 | `0x4000` | RAM or Flash |
| ^^ | `0x5FFF` | ^^ |
| 3 | `0x6000` | RAM or Flash |
| ^^ | `0x7FFF` | ^^ |
```

```{table} CPU Memory Map for the F256 (Banks 4--7)
:name: tab:cpu_mem_map_4_7
:class: cell-spans

| Bank | Address | Purpose |
| :---: | :---: | --- |
| 4 | `0x8000` | RAM or Flash |
| ^^ | `0x9FFF` | ^^ |
| 5 | `0xA000` | RAM or Flash |
| ^^ | `0xBFFF` | ^^ |
| 6 | `0xC000` | RAM, Flash, I/O, Text mode character, or color data |
| ^^ | `0xDFFF` | ^^ |
| 7 | `0xE000` | RAM or Flash |
| ^^ | `0xFFFA` | ^^ |
| ^^ | `0xFFFA` | 65C02 NMI Vector |
| ^^ | `0xFFFB` | ^^ |
| ^^ | `0xFFFC` | 65C02 Reset Vector |
| ^^ | `0xFFFD` | ^^ |
| ^^ | `0xFFFE` | 65C02 IRQ Vector |
| ^^ | `0xFFFF` | ^^ |
```

```{include} io-page-0-tab.md
```

::::{container} page-refs
```{table} Memory Map for I/O Page 1
:name: tab:map_io_1
:class: cell-spans

| Start | End | Purpose | Reference |
| :---: | :---: | --- | --- |
| `0xC000` | `0xC7FF` | Text Mode Font Set 0 Memory | {chapref}`text`: {secref}`text_font` |
| `0xC800` | `0xCFFF` | Text Mode Font Set 1 Memory | ^^ |
| `0xD000` | `0xD3FF` | Graphics Color LUT 0 | {tableref}`graph_cluts` |
| `0xD400` | `0xD7FF` | Graphics Color LUT 1 | ^^ |
| `0xD800` | `0xDBFF` | Graphics Color LUT 2 | ^^ |
| `0xDC00` | `0xDFFF` | Graphics Color LUT 3 | ^^ |
```
::::
