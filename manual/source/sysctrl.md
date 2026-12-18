# System control registers

## The buzzer and status LEDs

The F256 has several software-controllable LEDs. There are the SD card access LED and the power LED, but there are also two status LEDs on the board which may be controlled either manually or set to flash automatically. All the LEDs under "manual" control can be controlled by setting or clearing their relevant flags in the `SYS0` register (`$D6A0`) (see {tableref}`sys_ctrl_reg`). The power LED is controlled by PWR_LED. The SD card LED is controlled by SD_LED.

```{table} System control registers
:name: tab:sys_ctrl_reg
:class: cell-spans

| Address |  R/W  |  Name  |    7    |   6   |    5    |   4   |   3    |   2    |   1   |   0   |
| :-----: | :---: | :----: | :-----: | :---: | :-----: | :---: | :----: | :----: | :---: | :---: |
| `$D6A0` |   W   | `SYS0` |  RESET  |  ---  | CAP_EN  | BUZZ  |   L1   |   L0   | SD_L  | PWR_L |
| `$D6A0` |   R   | `SYS0` |   ---   | SD_WP |  SD_CD  | BUZZ  |   L1   |   L0   | SD_L  | PWR_L |
| `$D6A1` |  R/W  | `SYS1` | L1_RATE |   >   | L0_RATE |   >   | SID_ST | PSG_ST | L1_MN | L0_MN |
```

The two status LEDs on the board are a little more complex. They may be in manual or automatic mode. The two flags L0_MN and L1_MN in `SYS1` control which mode they are in. If an LED's flag is set (`1`), then the LED is under manual control and its equivalent flag in `SYS0` controls whether the LED is on or off. If the flag is clear, then the LED is set to flash automatically, and the LED's flashing rate will be set by pair of bits L0_RATE or L1_RATE according to {tableref}`led_rates`.

The flag PSG_ST controls how the output of the PSG sound chips are mixed. If clear (`0`), the PSGs will be mixed for monaural output (both will go to both left and right channels). If set (`1`), the left PSG will go to the left channel, and the right PSG will go to the right channel. This allows a program to use the PSGs as either independent 4 voice channels in stereo or as a monaural 8 voice channels.

The flag SID_ST controls how the output of the SID devices are mixed. If clear (`0`), the SIDs will be mixed for monaural output (both will go to both left and right channels). If set (`1`), the left SID will go to the left channel, and the right SID will go to the right channel. This allows a program to use the SIDs as either independent 3 voice channels in stereo or as a monaural 6 voice channels.

For the PC speaker, there is the BUZZ flag. By toggling BUZZ, a program can tweak the speaker and make a noise.

```{note}
CAP_EN is only on the F256k. If set, it enables the RGB LED for the shift lock key. It is ignored on the F256.
Likewise, the F256k does not have a built-in buzzer, so BUZZ is ignored on the F256k. The SID_ST flag is also available on the F256k only. The same functionality is provided by jumpers on the F256jr board.
```

```{table} LED flash rates
:name: tab:led_rates

| RATE1 | RATE0 | Rate  |
| :---: | :---: | :---: |
|  `0`  |  `0`  |  1s   |
|  `0`  |  `1`  | 0.5s  |
|  `1`  |  `0`  | 0.4s  |
|  `1`  |  `1`  | 0.2s  |
```

## Software reset

A program can trigger a system reset. This can be done by writing the value `$DE` to `$D6A2` and the value `AD` to `$D6A3` to validate that a reset is really intended (see {tableref}`sys_reset`), setting the most significant bit (RESET) of `$D6A0`, and then clearing the RESET bit to actually trigger the reset.

```{table} System reset
:name: tab:sys_reset
:class: cell-spans

| Address |  R/W  |  Name  |                   7                   |   6   |   5   |   4   |   3   |   2   |   1   |   0   |
| :-----: | :---: | :----: | :-----------------------------------: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `$D6A2` |  R/W  | `RST0` | Set to `$DE` to enable software reset |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6A3` |  R/W  | `RST1` | Set to `$AD` to enable software reset |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
```

## Random numbers

The F256 has a built-in pseudo-random number generator that produces 16-bit random numbers (see {tableref}`rng_reg`). To use the random number generator, a program just sets the enable flag and then reads the random numbers from `RNDL` and `RNDH` (`$D6A4` and `$D6A5`). The program can set the seed value to better randomize the numbers by storing a seed value in those same locations and then toggling SEED_LD (set to load the seed value then reclear).

```{table} Random number generator
:name: tab:rng_reg
:class: cell-spans

| Address |  R/W  |    Name    |     7      |   6   |   5   |   4   |   3   |   2   |    1    |   0    |
| :-----: | :---: | :--------: | :--------: | :---: | :---: | :---: | :---: | :---: | :-----: | :----: |
| `$D6A4` |   W   |  `SEEDL`   | SEED[7…0]  |   >   |   >   |   >   |   >   |   >   |    >    |   >    |
| `$D6A4` |   R   |   `RNDL`   |  RND[7…0]  |   >   |   >   |   >   |   >   |   >   |    >    |   >    |
| `$D6A5` |   W   |  `SEEDH`   | SEED[15…0] |   >   |   >   |   >   |   >   |   >   |    >    |   >    |
| `$D6A5` |   R   |   `RNDH`   | RND[15…0]  |   >   |   >   |   >   |   >   |   >   |    >    |   >    |
| `$D6A6` |   W   | `RND_CTRL` |    ---     |   >   |   >   |   >   |   >   |   >   | SEED_LD | ENABLE |
| `$D6A6` |   R   | `RND_STAT` |    DONE    |  ---  |   >   |   >   |   >   |   >   |    >    |   >    |
```

ENABLE
: set to turn on the random number generator

SEED_LD
: set to load a value stored in `SEEDL` and `SEEDH` as the seed value for the random number generator

`RNDL` and `RNDH`
: read 16-bit random numbers from these registers when the random number generator is enabled

## Machine ID and version information

Nine registers are set aside to identify the machine, the version of the printed circuit board, and the version of the FPGA. See {tableref}`machine_id_ver` for the various registers. All the registers are read-only, and only the chip information will change over the course of the machine's life span. The machine ID contains a four-bit code that is common between all the Foenix machines (see {tableref}`machine_ids`).

For the F256, the machine ID will be `$02`. For the F256k, the machine ID will be `$12`.

```{table} Machine ID and versions
:name: tab:machine_id_ver
:class: cell-spans

| Address |  R/W  |   Name   |                 7                  |   6   |   5   |   4   |   3   |   2   |   1   |   0   |
| :-----: | :---: | :------: | :--------------------------------: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `$D6A7` |   R   |  `MID`   |                ---                 |   >   |   >   |  ID   |   >   |   >   |   >   |   >   |
| `$D6A8` |   R   | `PCBID0` |       ASCII character 0: "B"       |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6A9` |   R   | `PCBID1` |       ASCII character 1: "0"       |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6AA` |   R   | `CHSV0`  | TinyVicky subversion in BCD (low)  |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6AB` |   R   | `CHSV1`  | TinyVicky subversion in BCD (high) |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6AC` |   R   |  `CHV0`  |   TinyVicky version in BCD (low)   |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6AD` |   R   |  `CHV1`  |  TinyVicky version in BCD (high)   |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6AE` |   R   |  `CHN0`  |   TinyVicky number in BCD (low)    |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6AF` |   R   |  `CHN1`  |   TinyVicky number in BCD (high)   |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6EB` |   R   | `PCBMA`  |       PCB Major Rev (ASCII)        |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6EC` |   R   | `PCBMI`  |       PCB Minor Rev (ASCII)        |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6ED` |   R   |  `PCBD`  |           PCB Day (BCD)            |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6EE` |   R   |  `PCBM`  |          PCB Month (BCD)           |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
| `$D6EF` |   R   |  `PCBY`  |           PCB Year (BCD)           |   >   |   >   |   >   |   >   |   >   |   >   |   >   |
```

```{table} Machine IDs
:name: tab:machine_ids

| MID4  | MID3  | MID2  | MID1  | MID0  |  Machine  |
| :---: | :---: | :---: | :---: | :---: | :-------: |
|  `0`  |  `0`  |  `0`  |  `0`  |  `0`  | C256 FMX  |
|  `0`  |  `0`  |  `0`  |  `0`  |  `1`  |  C256 U   |
|  `0`  |  `0`  |  `0`  |  `1`  |  `0`  |   F256    |
|  `1`  |  `0`  |  `0`  |  `1`  |  `0`  |   F256k   |
|  `0`  |  `0`  |  `0`  |  `1`  |  `1`  | A2560 Dev |
|  `0`  |  `0`  |  `1`  |  `0`  |  `0`  |   Gen X   |
|  `0`  |  `0`  |  `1`  |  `0`  |  `1`  |  C256 U+  |
|  `0`  |  `0`  |  `1`  |  `1`  |  `0`  | Reserved  |
|  `0`  |  `0`  |  `1`  |  `1`  |  `1`  | Reserved  |
|  `0`  |  `1`  |  `0`  |  `0`  |  `0`  |  A2560 X  |
|  `0`  |  `1`  |  `0`  |  `0`  |  `1`  |  A2560 U  |
|  `0`  |  `1`  |  `0`  |  `1`  |  `0`  |  A2560 M  |
|  `0`  |  `1`  |  `0`  |  `1`  |  `1`  |  A2560 K  |
```
