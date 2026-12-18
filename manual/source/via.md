# Versatile Interface Adapter

The F256 includes a Western Design Center WDC65C22 versatile interface adapter or VIA. The VIA provides several useful features for I/O and timing:

- Two independent I/O ports of eight parallel bits (PA, and PB).

- Four handshake control lines (CA1, CA2, CB1, and CB2)

- Programmable serial register for serial I/O operations

- Two independent timer counters

On the F256jr, the VIA is connected to header which is compatible with the keyboard header on the Commodore VIC-20 and C-64. This means that a Commodore compatible keyboard could be connected to the F256 and used for keyboard input with appropriate programming. The VIA also provides access to the two Atari-style joystick ports. The pins could also be used for general purpose I/O, although the voltage levels are for 3.3 volt logic instead of the 5 volt logic used in older 8-bit machines. The internal circuitry of the VIA's port A and port B I/O pins is shown in {figref}`via_pin`.

```{note}
While the F256jr has a single VIA, the F256k has two VIA chips. The second VIA chip is located at `$DB00`. The purpose of this second VIA is to manage the built-in keyboard of the F256k, while the first VIA is used solely for the joystick. On the F256jr, the single VIA handles either the joystick or the keyboard. See {secref}`f256k_kbd` in {chapref}`kbd-mouse` for a more complete description of the keyboard.
```

A complete description of the VIA would be rather long, so this guide will merely list out the register addresses and provide a quick break-down on the register functions. For a complete description, please see the data sheet from Western Design Center. See {tableref}`via_reg` for a listing of all the VIA registers.

```{table} VIA registers
:name: tab:via_reg

| Address |  R/W  |  Name   | Purpose                        |
| :-----: | :---: | :-----: | ------------------------------ |
| `$DC00` |  R/W  | `IORB`  | Port B data                    |
| `$DC01` |  R/W  | `IORA`  | Port A data                    |
| `$DC02` |  R/W  | `DDRB`  | Port B Data Direction Register |
| `$DC03` |  R/W  | `DDRA`  | Port A Data Direction Register |
| `$DC04` |  R/W  | `T1C_L` | Timer 1 Counter Low            |
| `$DC05` |  R/W  | `T1C_H` | Timer 1 Counter High           |
| `$DC06` |  R/W  | `T1L_L` | Timer 1 Latch Low              |
| `$DC07` |  R/W  | `T1L_H` | Timer 1 Latch High             |
| `$DC08` |  R/W  | `T2C_L` | Timer 2 Counter Low            |
| `$DC09` |  R/W  | `T2C_H` | Timer 2 Counter High           |
| `$DC0A` |  R/W  |  `SDR`  | Serial Data Register           |
| `$DC0B` |  R/W  |  `ACR`  | Auxiliary Control Register     |
| `$DC0C` |  R/W  |  `PCR`  | Peripheral Control Register    |
| `$DC0D` |  R/W  |  `IFR`  | Interrupt Flag Register        |
| `$DC0E` |  R/W  |  `IER`  | Interrupt Enable Register      |
| `$DC0F` |  R/W  | `IORA2` | Port A data (no handshake)     |
```

```{table} VIA control registers
:name: tab:via_ctrl_reg
:class: cell-spans

| Name  |    7     |   6   |    5    |    4     |    3     |   2   |   1    |    0     |
| :---: | :------: | :---: | :-----: | :------: | :------: | :---: | :----: | :------: |
| `ACR` | T1_CTRL  |   >   | T2_CTRL | SR_CTRL  |    >     |   >   | PBL_EN |  PAL_EN  |
| `PCR` | CB2_CTRL |   >   |    >    | CB1_CTRL | CA2_CTRL |   >   |   >    | CA1_CTRL |
| `IFR` |   IRQF   |  T1F  |   T2F   |   CB1F   |   CB2F   |  SRF  |  CA1F  |   CA2F   |
| `IER` |   SET    |  T1E  |   T2E   |   CB1E   |   CB2E   |  SRE  |  CA1E  |   CA2E   |
```

`IORA`
: Input/Output Register for Port A. The eight bits correspond to the eight pins on port A.

`DDRA`
: Data Direction Register for Port A. Each bit configures the corresponding pin to be input (`0`) or output (`1`).

`IORB`
: Input/Output Register for Port B. The eight bits correspond to the eight pins on port B.

`DDRB`
: Data Direction Register for Port B. Each bit configures the corresponding pin to be input (`0`) or output (`1`).

`T1C_L`, `T1C_H`
: Timer 1 counter value

`T1L_L`, `T1L_H`
: Timer 1 latch

`T2C_L`, `T2C_H`
: Timer 2 counter value

`SDR`
: is the shift register. Serial input may be read here, or data may be written here to be shifted out.

`ACR`
: Auxiliary Control Register. Contains fields to control the function of timer 1, timer 2, the shift register, and how Port A and Port B latch data. See {tableref}`via_ctrl_reg` for details.

`PCR`
: Peripheral Control Register. Contains fields to control how the CA1, CA2, CB1, and CB2 handshake pins are used. See {tableref}`via_ctrl_reg` for details.

`IFR`
: Interrupt Flag Register. Contains flags indicating which condition triggered an interrupt request. Possible conditions are timer 1, timer 2, CB1, CB2, CA1, CA2, and shift register complete. See {tableref}`via_ctrl_reg` for details.

`IER`
: Interrupt Enable Register. Contains flags to enable or disable interrupts based on the different possible conditions. See {tableref}`via_ctrl_reg` for details.

`IORA2`
: Same as `IOPA` except that the built-in handshaking capability is not used.

```{figure} images/via_pin_drivers.png
:name: fig:via_pin
:scale: 65%

VIA pin internal circuitry
```
