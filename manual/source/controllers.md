# Game controllers

The F256 allows you to connect either Atari style joysticks or NES/SNES style gamepads as game controllers. The two different styles of controllers are used differently and are supported by different registers on the F256. Note: Atari style analog devices are not supported (*e.g.* paddles, analog joysticks, analog mice).

## Atari style joysticks

The F256jr has two IDC headers that can be connected to a DE-9 socket to allow Atari style joysticks to be used (see {figref}`joystick_ports` for the pinouts). Joystick header 0 is wired to the pins of Port B of the VIA (see {chapref}`via`), and joystick header 1 is connected to Port A. The various joystick switches are connected to the ports in same manner as on the C-64, with the exception that more buttons are supported (see {tableref}`via_joystick`). On the F256k, the DE-9 connectors are supplied on the board and are on the right-hand side of the case; there is no need for an adapter cable.

```{figure} images/f256_port_joystick.*
:name: fig:joystick_ports
:scale: 65%

Joystick port pinouts
```

In order to use the joysticks, the DDR bits for the ports must be set to `0` for input. Then the input/output register for the port may be read. If a button or switch is closed on the joystick, the corresponding bit in the I/O register will be clear (`0`). If the button is not pressed, the bit will be set (`1`).

As a reminder: be aware that the WDC65C22 on the F256 is being used with a 3.3 volt supply. This means that any device plugged into the joystick ports should be 3.3 volt tolerant and should not raise any pin above 3.3 volts, otherwise damage could occur.

```{table} Joystick flags
:name: tab:via_joystick

|   7   |    6    |    5    |    4    |   3   |   2   |   1   |   0   |
| :---: | :-----: | :-----: | :-----: | :---: | :---: | :---: | :---: |
|  ---  | BUTTON2 | BUTTON1 | BUTTON0 | RIGHT | LEFT  | DOWN  |  UP   |
```

(ex:read-joystick)=
### Displaying joystick 1

In this example, we will poll joystick 1 and print out the state of all the buttons by printing the byte we read from the joystick port as a simple binary number. The example will try to be a little smart by only printing the value when the value has changed. NOTE: this example expects OpenKernal to be installed, and will call two of its routines for initializing the screen and printing a character.

First, we initialize the screen, the variable we use to track the old value of the joystick port, and the VIA (setting port A to be an input port):

```64tass
ok_cint = $FF81                         ; OpenKernal: init the screen
ok_cout = $FFD2                         ; OpenKernal: print the character in A

; Variables

* = $0080

value:      .byte ?                     ; Variable for the old joystick value
prv:        .byte ?                     ; Copy of value for printing

* = $e000

start:      jsr ok_cint                 ; Set up the screen

            lda #$FF                    ; Set the previous value to $FF
            sta value

            stz MMU_IO_CTRL             ; Switch to I/O Page 0

            lda #$00                    ; Set VIA Port A to input
            sta VIA_DDRA
```

Next, we print the OpenKernal code to clear the screen, and we print out the byte in `value` as a binary number.

```64tass
loop1:      lda #147                    ; Print the CBM clear screen code
            jsr ok_cout

            lda value                   ; Copy the value to prv
            sta prv

            ldx #8                      ; Loop for all eight bits
loop2:      asl prv                     ; Shift MSB into the carry
            bcc is0                     ; If it's 0, print '0'

            lda #'1'                    ; Otherwise, print '1'
            jsr ok_cout
            bra repeat                  ; And go to the next bit

is0:        lda #'0'                    ; Print '0'
            jsr ok_cout

repeat:     dex                         ; Count down
            bne loop2                   ; Repeat until we've done all 8 bits
```

Next, we read the value of port A. If it is different from `value`, we save it to `value` and go back to print the byte we read. Otherwise, we keep waiting and polling the joystick port.

```64tass
            stz MMU_IO_CTRL             ; Switch to I/O Page 0

wait:       lda VIA_IORA                ; Get the status of port A
            cmp value                   ; Is it different from before?
            beq wait                    ; Yes: keep waiting

            sta value                   ; Save this value as the previous one
            bra loop1                   ; And go to print it
```

## NES/SNES gamepads

The F256 also provides support for NES/SNES compatible gamepads. NES gamepads work a little differently from Atari style joysticks. Where Atari style joysticks are directly readable through the VIA ports, NES gamepads communicate to the F256 through a serial interface. To read the gamepad, a program needs to first send the signal to the gamepad to capture the status of all the buttons, then the program needs to trigger the system to transfer the button status over the serial interface to the computer. This transfer takes a few clock cycles, since it is done serially, so the program needs to wait until the NES registers indicate that the transfer is done.

Before any transfer is done, the program must specify (by setting or clearing the MODE bit) whether the gamepad is NES compatible or SNES compatible. NES gamepads only send 8 bits of data, but SNES controllers send 12 bits. The NES/SNES data register are arranged differently depending on the value of MODE.

The process the program follows to read the state of the gamepad is:

1. Set NES_EN of `NES_CTRL` to enable the NES/SNES support (see {tableref}`nes_registers`) and set or clear MODE, to choose between NES mode or SNES mode.
2. Set NES_TRIG of `NES_CTRL` to sample the buttons and transfer the data to the registers.
3. Read `NES_STAT` and wait until the DONE bit is set
4. Check the appropriate NES or SNES control registers (see {tableref}`nes_data_reg`)
5. Clear NES_TRIG

```{table} NES/SNES gamepad registers
:name: tab:nes_registers
:class: cell-spans

| Address |  R/W  |    Name    |    7     |   6   |   5   |   4   |   3   |   2   |   1   |   0    |
| :-----: | :---: | :--------: | :------: | :---: | :---: | :---: | :---: | :---: | :---: | :----: |
| `$D880` |   W   | `NES_CTRL` | NES_TRIG |  ---  |   >   |   >   |   >   | MODE  |  ---  | NES_EN |
| `$D880` |   R   | `NES_STAT` | NES_TRIG | DONE  |  ---  |   >   |   >   | MODE  |  ---  | NES_EN |
```

`NES_CTRL`
: Set (`1`) to start the process of sampling the buttons.

DONE
: If set (`1`), the gamepad status has been read into the registers, and is available for reading

MODE
: If set (`1`), the gamepad is expected to be an SNES compatible controller. If clear (`0`), the gamepad is expected to be an NES compatible controller.

NES_EN
: If set (`1`), enables NES/SNES controller support.

```{table} NES/SNES data registers
:name: tab:nes_data_reg
:class: cell-spans

| MODE  | Address |  Pad  |   7   |   6   |   5    |   4   |   3   |   2   |   1   |   0   |
| :---: | :-----: | :---: | :---: | :---: | :----: | :---: | :---: | :---: | :---: | :---: |
|  `0`  | `$D884` |   0   |   A   |   B   | SELECT | START |  UP   | DOWN  | LEFT  | RIGHT |
|  ^^   | `$D886` |   1   |   A   |   B   | SELECT | START |  UP   | DOWN  | LEFT  | RIGHT |
|  ^^   | `$D888` |   2   |   A   |   B   | SELECT | START |  UP   | DOWN  | LEFT  | RIGHT |
|  ^^   | `$D88A` |   3   |   A   |   B   | SELECT | START |  UP   | DOWN  | LEFT  | RIGHT |
|  `1`  | `$D884` |   0   |   B   |   Y   | SELECT | START |  UP   | DOWN  | LEFT  | RIGHT |
|  ^^   | `$D885` |  ^^   |  ---  |   >   |   >    |   >   |   A   |   X   |   L   |   R   |
|  ^^   | `$D886` |   1   |   B   |   Y   | SELECT | START |  UP   | DOWN  | LEFT  | RIGHT |
|  ^^   | `$D887` |  ^^   |  ---  |   >   |   >    |   >   |   A   |   X   |   L   |   R   |
|  ^^   | `$D888` |   2   |   B   |   Y   | SELECT | START |  UP   | DOWN  | LEFT  | RIGHT |
|  ^^   | `$D889` |  ^^   |  ---  |   >   |   >    |   >   |   A   |   X   |   L   |   R   |
|  ^^   | `$D88A` |   3   |   B   |   Y   | SELECT | START |  UP   | DOWN  | LEFT  | RIGHT |
|  ^^   | `$D88B` |  ^^   |  ---  |   >   |   >    |   >   |   A   |   X   |   L   |   R   |
```

NOTE: If you want to use NES/SNES controllers with the F256, you will need to add an adapter to convert the common port to NES and SNES connectors. The Foenix shop has the adapter, which comes in one of two flavors: one for the F256 (which has an IDC pin header on the board for the NES/SNES controllers), and one for the F256k (which has a 9 pin mini-DIN connector on the back).
