(chap:interrupts)=
# Interrupt Controller

The 65C02 has two interrupts: non-maskable interrupts (NMI) for high priority events, and the regular interrupt request line (IRQ) for normal priority events. Currently, the F256 series of computers do not use NMI for any purpose, so the only interrupt is the IRQ line. There are many devices on the F256 which can trigger interrupts, so to save the interrupt handler the chore of querying each device in turn, the F256 provides an interrupt controller module.

The individual devices route their interrupt request signals to the interrupt controller. When an interrupt comes in, the controller knows which device it is and decides whether to forward the interrupt to the CPU. The interrupt handler can then query the interrupt handler to see which device or devices have interrupts pending and can then acknowledge them once they have been properly handled.

Each interrupt that the interrupt controller manages belongs to one of three separate groups. Each group manages at most eight interrupts, and each interrupt within that group has its own bit within the group. That bit is used in the four registers that control the interrupts for that group (see table {numref}`%s <tab:int_reg>`). The four different registers for each group are:

`PENDING`
: In this register, there are eight flags, one for each interrupt in the group. When reading the register, if the flag is set, the interrupt controller has received that interrupt. When writing to the register, setting a flag will clear the pending status of the interrupt.

`POLARITY`
: This register, together with `EDGE`, controls how the interrupt controller interprets the inputs to recognize an interrupt condition (see table {numref}`%s <tab:int_pol_edge>`).

`EDGE`
: This register, together with `POLARITY`, controls how the interrupt controller interprets the inputs to recognize an interrupt condition (see table {numref}`%s <tab:int_pol_edge>`).

`MASK`
: This register controls whether interrupts asserted by the devices will trigger an IRQ. If an interrupt's flag is set in the `MASK` register, then the interrupt will be ignored. If the flag is clear, the interrupt being asserted by the device will trigger an IRQ on the processor.

```{table} Interrupt Registers
:name: tab:int_reg
:class: cell-spans

| Group | Address | Name |
| :---: | :---: | :---: |
| 0 | `0xD660` | `INT_PENDING_0` |
| ^^ | `0xD664` | `INT_POLARITY_0` |
| ^^ | `0xD668` | `INT_EDGE_0` |
| ^^ | `0xD66C` | `INT_MASK_0` |
| 1 | `0xD661` | `INT_PENDING_1` |
| ^^ | `0xD665` | `INT_POLARITY_1` |
| ^^ | `0xD669` | `INT_EDGE_1` |
| ^^ | `0xD66D` | `INT_MASK_1` |
| 2 | `0xD662` | `INT_PENDING_2` |
| ^^ | `0xD666` | `INT_POLARITY_2` |
| ^^ | `0xD66A` | `INT_EDGE_2` |
| ^^ | `0xD66E` | `INT_MASK_2` |
```

The interrupt controller registers are divided on the F256 into three groups: 0, 1, and 2. Group 0 represents seven of the interrupts: two video interrupts, two PS/2 controller interrupts, two timer interrupts, and the DMA interrupt. Group 1 represents the other interrupts: UART, real time clock, VIA, and the SD card controller. Group 2 represents interrupts used by the IEC serial port. See tables {numref}`%s <tab:int_group_0>`, {numref}`%s <tab:int_group_1>`, and {numref}`%s <tab:int_group_2>` to see how device interrupts are assigned to their groups.

NOTE: Some devices on the F256 have their own interrupt enable flags (separate from the mask flags). For example, the 65C22 VIA has an interrupt enable bit in one of its registers and will not send an interrupt to the F256's interrupt controller if that bit is not enabled. For such devices, the interrupt enable flag on the device must be set and the corresponding mask bit in the interrupt controller must be clear in order for interrupts to be sent to the CPU. Other devices, like VICKY, do not have a separate enable flag. In their case, only their corresponding mask bits must be cleared to enable their interrupts.

```{table} Interrupt Group 0 Bit Assignments
:name: tab:int_group_0

| Bit | Name | Purpose |
| :---: | :---: | --- |
| `0x01` | INT_VKY_SOF | TinyVicky Start Of Frame interrupt. |
| `0x02` | INT_VKY_SOL | TinyVicky Start Of Line interrupt |
| `0x04` | INT_PS2_KBD | PS/2 keyboard event |
| `0x08` | INT_PS2_MOUSE | PS/2 mouse event |
| `0x10` | INT_TIMER_0 | TIMER0 has reached its target value |
| `0x20` | INT_TIMER_1 | TIMER1 has reached its target value |
| `0x40` | RESERVED |  |
| `0x80` | Cartridge | Interrupt asserted by the cartidge |
```

```{table} Interrupt Group 1 Bit Assignments
:name: tab:int_group_1

| Bit | Name | Purpose |
| :---: | :---: | --- |
| `0x01` | INT_UART | The UART is ready to receive or send data |
| `0x02` | RESERVED |  |
| `0x04` | RESERVED |  |
| `0x08` | RESERVED |  |
| `0x10` | INT_RTC | Event from the real time clock chip |
| `0x20` | INT_VIA0 | Event from the 65C22 VIA chip |
| `0x40` | INT_VIA1 | F256k Only: Local keyboard |
| `0x80` | INT_SDC_INS | User has inserted an SD card |
```

```{table} Interrupt Group 2 Bit Assignment
:name: tab:int_group_2

| Bit | Name | Purpose |
| :---: | :---: | --- |
| `0x01` | IEC_DATA_i | IEC Data In |
| `0x02` | IEC_CLK_i | IEC Clock In |
| `0x04` | IEC_ATN_i | IEC ATN In |
| `0x08` | IEC_SREQ_i | IEC SREQ In |
| `0x10` | RESERVED |  |
| `0x20` | RESERVED |  |
| `0x40` | RESERVED |  |
| `0x80` | RESERVED |  |
```

The Start Of Frame (SOF) and Start of Line (SOL) interrupts could use some further explanation. The SOF interrupt is raised at the beginning of the vertical blanking period, when the raster has reached the bottom of the screen and starts to return to the top. This interrupt is raised either 60 times a second or 70 times a second, depending on the value of CLK_70 (see table {numref}`%s <tab:vky_master_ctrl_reg>`), which sets the base resolution of the screen. The SOF interrupt is good for timing updates to graphics (like placement of sprites) to avoid screen tearing. It can also be used for rough timing of events, provided the code takes into account the fact that the timing changes with screen resolution. The Start of Line interrupt is raised when the raster line has reached a target line (see table {numref}`%s <tab:lint_reg>`). When the interrupt is raised, the raster is in the process of drawing the screen and has reached the desired target line.

As an example of working with the interrupt controller, let's try using the SOF interrupt to alter the character in the upper left corner.

To start, we will need to install our interrupt handler to respond to IRQs. For this example, we're going to completely take over interrupt processing, so we'll do some things we wouldn't ordinarily do. Also, since an interrupt could come in while we're setting things, up, we need to be careful about how we do things.

1. First, we want to disable IRQs at the CPU level.
1. Then we set the interrupt vector.
1. Next, we want to mask off all but the SOF interrupt, since that is the only one we will process (in real programs, we will either need to handle several interrupts or play nicely with the operating system).
1. Now, there might be interrupts that came in earlier, so we will just clear all the pending interrupt flags to ensure the program starts cleanly.
1. Finally, we enable CPU interrupt handling again and loop forever... processing the SOF interrupt when it comes in.

```64tass
VIRQ = $FFFE

INT_PEND_0 = $D660  ; Pending register for interrupts 0 - 7
INT_PEND_1 = $D661  ; Pending register for interrupts 8 - 15
INT_MASK_0 = $D66C  ; Mask register for interrupts 0 - 7
INT_MASK_1 = $D66D  ; Mask register for interrupts 8 - 15

start:      ; Disable IRQ handling
            sei

            ; Load my IRQ handler into the IRQ vector
            ; NOTE: this code just takes over IRQs completely. It could save
            ;       the pointer to the old handler and chain to it when it has
            ;       handled its interrupt. But what is proper really depends on
            ;       what the program is trying to do.
            lda #<my_handler
            sta VIRQ
            lda #>my_handler
            sta VIRQ+1

            ; Mask off all but the SOF interrupt
            lda #$ff
            sta INT_MASK_1
            and #~INT00_VKY_SOF
            sta INT_MASK_0

            ; Clear all pending interrupts
            lda #$ff
            sta INT_PEND_0
            sta INT_PEND_1

            ; Put a character in the upper right of the screen
            lda #SYS_CTRL_TEXT_PG
            sta SYS_CTRL_1

            lda #'@'
            sta $c000

            ; Set the color of the character
            lda #SYS_CTRL_COLOR_PG
            sta SYS_CTRL_1

            lda #$F0
            sta $c000

            ; Go back to I/O page 0
            stz SYS_CTRL_1

            ; Make sure we're in text mode
            lda #$01            ; enable TEXT
            sta $D000           ; Save that to VICKY master control register 0
            stz $D001

            ; Re-enable IRQ handling
            cli
```

To actually process the interrupt, we need to read and then increment the character at the start of the screen, clear the pending flag for the SOF interrupt, and then return. However, the screen and the interrupt control registers are in different I/O banks, so we'll need to change the I/O bank a couple of times during interrupt processing. So, the first thing we will do is to save the value of the system control register at `0x0001`, so we can restore it before we return from the interrupt.

```64tass
SYS_CTRL_1 = $0001
SYS_CTRL_TEXT_PG = $02

my_handler: pha

            ; Save the system control register
            lda SYS_CTRL_1
            pha

            ; Switch to I/O page 0
            stz SYS_CTRL_1

            ; Check for SOF flag
            lda #INT00_VKY_SOF
            bit INT_PEND_0
            beq return              ; If it's zero, exit the handler

            ; Yes: clear the flag for SOF
            sta INT_PEND_0

            ; Move to the text screen page
            lda #SYS_CTRL_TEXT_PG
            sta SYS_CTRL_1

            ; Increment the character at position 0
            inc $c000

            ; Restore the system control register
return:     pla
            sta SYS_CTRL_1

            ; Return to the original code
            pla
            rti
```

### Polarity and Edge Controls

The `POLARITY` and `EDGE` registers work together to control how the interrupt controller recognizes an interrupt condition from the input signal. The `EDGE` register controls if the interrupt is triggered by the transition of the signal between high and low, and `POLARITY` controls which direction or logic level is the triggering condition. Table {numref}`%s <tab:int_pol_edge>` lists how the two work together to choose the specific condition.

For groups 0 and 1, these registers are really not needed, and they should be left in their default settings. For group 2, these registers will be more useful for recognizing changes to the IEC input lines.

```{table} Interrupt Polarity and Edge Function
:name: tab:int_pol_edge

| EDGE | POLARITY | Function |
| :---: | :---: | --- |
| `0` | `0` | Interrupt is triggered if input line is LOW |
| `0` | `1` | Interrupt is triggered if input line is HIGH |
| `1` | `0` | Interrupt is triggered when the input transitions from HIGH to LOW |
| `1` | `1` | Interrupt is triggered when the input transitions from LOW to HIGH |
```
