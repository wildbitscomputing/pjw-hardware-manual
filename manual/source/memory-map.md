# Memory maps

```{table} System memory map for the F256
:name: tab:sys_mem_map
:class: cell-spans

|  Address  | Purpose                                              |
| :-------: | ---------------------------------------------------- |
| `$000000` | System RAM for programs, data, and graphics (512 KB) |
| `$07FFFF` | ^^                                                   |
| `$080000` | Flash memory (512 KB)                                |
| `$0FFFFF` | ^^                                                   |
| `$100000` | Expansion RAM for programs, and data (256 KB)        |
| `$13FFFF` | ^^                                                   |
| `$140000` | Reserved                                             |
| `$1FFFFF` | ^^                                                   |
```

```{table} CPU memory map for the F256 (banks 0--3)
:name: tab:cpu_mem_map
:class: cell-spans

| Bank  | Address | Purpose                          |
| :---: | :-----: | -------------------------------- |
|   0   | `$0000` | MMU Memory Control Register      |
|  ^^   | `$0001` | MMU I/O Control Register         |
|  ^^   | `$0002` | RAM or Flash                     |
|  ^^   | `$0007` | ^^                               |
|  ^^   | `$0008` | RAM, Flash, or MMU LUT Registers |
|  ^^   | `$000F` | ^^                               |
|  ^^   | `$0010` | 65C02 Page Zero                  |
|  ^^   | `$00FF` | ^^                               |
|  ^^   | `$0100` | 65C02 Stack                      |
|  ^^   | `$01FF` | ^^                               |
|       | `$0200` | RAM or Flash                     |
|       | `$1FFF` | ^^                               |
|   1   | `$2000` | RAM or Flash                     |
|  ^^   | `$3FFF` | ^^                               |
|   2   | `$4000` | RAM or Flash                     |
|  ^^   | `$5FFF` | ^^                               |
|   3   | `$6000` | RAM or Flash                     |
|  ^^   | `$7FFF` | ^^                               |
```

```{table} CPU memory map for the F256 (banks 4--7)
:name: tab:cpu_mem_map_4_7
:class: cell-spans

| Bank  | Address | Purpose                                             |
| :---: | :-----: | --------------------------------------------------- |
|   4   | `$8000` | RAM or Flash                                        |
|  ^^   | `$9FFF` | ^^                                                  |
|   5   | `$A000` | RAM or Flash                                        |
|  ^^   | `$BFFF` | ^^                                                  |
|   6   | `$C000` | RAM, Flash, I/O, Text mode character, or color data |
|  ^^   | `$DFFF` | ^^                                                  |
|   7   | `$E000` | RAM or Flash                                        |
|  ^^   | `$FFFA` | ^^                                                  |
|  ^^   | `$FFFA` | 65C02 NMI Vector                                    |
|  ^^   | `$FFFB` | ^^                                                  |
|  ^^   | `$FFFC` | 65C02 Reset Vector                                  |
|  ^^   | `$FFFD` | ^^                                                  |
|  ^^   | `$FFFE` | 65C02 IRQ Vector                                    |
|  ^^   | `$FFFF` | ^^                                                  |
```

```{include} includes/io-page-0-tab.md
```

::::{container} page-refs
```{table} Memory map for I/O page 1
:name: tab:map_io_1
:class: cell-spans

|  Start  |   End   | Purpose                     | Reference                            |
| :-----: | :-----: | --------------------------- | ------------------------------------ |
| `$C000` | `$C7FF` | Text Mode Font Set 0 Memory | {chapref}`text`: {secref}`text_font` |
| `$C800` | `$CFFF` | Text Mode Font Set 1 Memory | ^^                                   |
| `$D000` | `$D3FF` | Graphics Color LUT 0        | {tableref}`graph_cluts`              |
| `$D400` | `$D7FF` | Graphics Color LUT 1        | ^^                                   |
| `$D800` | `$DBFF` | Graphics Color LUT 2        | ^^                                   |
| `$DC00` | `$DFFF` | Graphics Color LUT 3        | ^^                                   |
```
::::
