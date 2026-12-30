# Memory management

The F256 has 512 KB of system RAM which can be used for programs, data, and graphics. It also has 512 KB of read-only flash memory that can be used by whatever operating system is installed. Finally, the F256 comes with an expansion port and allows for 256KB of expansion RAM to be added. Now, the 65C02 CPU at the heart of the F256 has an address space of only 64 KB, so how can it access all this memory, not to mention the I/O devices on the system? The answer is paging. The F256 has a special memory management unit (MMU) that can swap banks of memory or I/O registers into and out of the memory space of the CPU.

To understand how it all works, we first need to look at how RAM and flash memory are handled by the F256. Because there are 1,280 KB of total storage on the system, the system has a 21-bit address bus to manage the memory. RAM and flash have address on that 21-bit bus as shown in {tableref}`memory`.

```{table} F256 memory layout
:name: tab:memory

| Start     | End       | Memory Type            |
| --------- | --------- | ---------------------- |
| `$000000` | `$07FFFF` | System RAM (512 KB)    |
| `$080000` | `$0FFFFF` | Flash Memory (512 KB)  |
| `$100000` | `$13FFFF` | Expansion RAM (256 KB) |
```

This memory is divided up into "banks" of 8 KB each. The 16-bit address space of the CPU is also divided up into 8 KB banks. The MMU allows the program to assign any bank of system memory to any bank of the CPU's memory. It does this through the use of memory look-up tables (LUT), which provide the upper bits needed to select the bank out of system memory for any given bank in CPU memory. It takes 13 bits to specify an address within 8 KB, which means for a 16-bit address from the CPU, the upper 3 bits are the bank number. Since the system bus is 21 bits, the upper 8 bits are used to address the correct 8 KB bank in the full system memory. So a MLUT must provide a 8-bit system bank number for each 3-bit bank number provided by the CPU. {figref}`mmu_address_xlate` shows the translation of a CPU address to a full system address through the currently selected memory MLUT.

```{figure} images/mmu_address_xlate.*
:name: fig:mmu_address_xlate
:scale: 65%

MMU address translation
```

The F256's MMU supports up to four MLUTs, only one of which is active at any given moment. This allows programs to define four different memory layouts and switch between them quickly, without having to alter a MLUT on the fly.

```{table} CPU memory banks
:name: tab:mem_banks

| Bank  | {bits}`A[15:13]` |  Start  |   End   |
| :---: | :--------------: | :-----: | :-----: |
|   0   |      `000`       | `$0000` | `$1FFF` |
|   1   |      `001`       | `$2000` | `$3FFF` |
|   2   |      `010`       | `$4000` | `$5FFF` |
|   3   |      `011`       | `$6000` | `$7FFF` |
|   4   |      `100`       | `$8000` | `$9FFF` |
|   5   |      `101`       | `$A000` | `$BFFF` |
|   6   |      `110`       | `$C000` | `$DFFF` |
|   7   |      `111`       | `$E000` | `$FFFF` |
```

(sec:io_banks)=
## I/O banks

Of the eight CPU memory banks, one is special. Bank 6 can be mapped to memory as the rest can, or it can be mapped to I/O registers, which are not memory mapped in the same way as RAM and flash. All I/O devices on the F256 therefore live within `$C000` through `$DFFF` on the CPU, but only if the MMU is set to map I/O to bank 6. There is quite a lot of I/O to access on the F256, so there are four different banks of I/O registers and memory that can be mapped to bank 6 (see {tableref}`io_banks`). Generally speaking, individual control registers for I/O are located in I/O bank 0, while larger I/O tables are stored in the other I/O banks:

```{table} I/O banks
:name: tab:io_banks

| I/O Bank | Purpose                                           |
| -------- | ------------------------------------------------- |
| 0        | Low level I/O registers                           |
| 1        | Text display font memory and graphics color MLUTs |
| 2        | Text display character matrix                     |
| 3        | Text display color matrix                         |
```

The MMU is controlled through two main registers, which are always at locations `$0000` and `$0001` in the CPU's address space (see {tableref}`mmu_registers`). These registers allow programs to select an active MLUT, edit a MLUT, and control bank 6:

```{table} MMU registers
:name: tab:mmu_registers
:class: cell-spans

| Address |  R/W  |      Name      |    7    |   6   |    5     |   4   |   3   |     2      |    1    |   0   |
| :-----: | :---: | :------------: | :-----: | :---: | :------: | :---: | :---: | :--------: | :-----: | :---: |
| `$0000` |  RW   | `MMU_MEM_CTRL` | EDIT_EN |  ---  | EDIT_LUT |   >   |  ---  |    ---     | ACT_LUT |   >   |
| `$0001` |  RW   | `MMU_IO_CTRL`  |   ---   |   >   |    >     |   >   |   >   | IO_DISABLE | IO_PAGE |   >   |
```

ACT_LUT
: these two bits specify which MLUT (0--3) is used to translate CPU bus address to system bus addresses.

EDIT_EN
: if set (`1`), this bit allows a MLUT to be edited by the program, and memory addresses `$0008`--`$0010` will be used by the MLUT being edited. If clear (`0`), those memory locations will be standard memory locations and will be mapped like the rest of bank 0.

EDIT_LUT
: if EDIT_EN is set, these two bits will specify which MLUT (0 - 3) is being edited and will appear in memory addresses `$0008`--`$0010`.

IO_DISABLE
: if set (`1`), bank 6 is mapped like any other memory bank. If clear (`0`), bank 6 is mapped to I/O memory.

IO_PAGE
: if IO_DISABLE is clear, these two bits specify which bank of I/O memory (0 - 3) is mapped to bank 6.

(ex:set-up-mlut)=
### Setting up a MLUT

In this example, we will set up MLUT 1 so that the first six banks of CPU memory map to the first banks of RAM, bank 7 of CPU memory maps to the first bank of flash memory, and bank 6 maps to the first I/O bank.

```64tass
    lda #$90      ; Active MLUT = 0, Edit MLUT#1
    sta $0000

    ldx #0        ; Start at bank 0
l1: txa           ; First 6 banks will just be the first banks of RAM
    sta $0008,x   ; Set the MLUT mapping for this bank
    inx           ; Move to the next bank
    cpx #6        ; Until we get to bank 6
    bne l1

    lda #$40      ; Bank 7 maps to $80000, first bank of flash
    sta $000f

    stz $0001     ; Bank 6 should be I/O bank 0

    lda #$01      ; Turn off MLUT editing, and switch to MLUT#1
    sta $0000
```

(sec:mmu_boot_config)=
## MMU boot configuration

While the MMU registers allow the MMU to select one of four memory MLUTs to be used for address translation or to be edited, in fact the F256's MMU actually has eight MLUTs in two sets of four. At any given time, only one of those sets of four MLUTs is active. One set of MLUTs is the "boot from RAM" set, and the other is the "boot from flash" set. As the names imply, one set is meant to allow you to boot the F256 to run code you have loaded into RAM (useful for development and debugging), while the other is meant to be used to boot up an operating system you have loaded into flash memory (useful for just running programs and playing games).

When the F256 powers on, it initializes the MLUTs in two different ways. The "boot from RAM" MLUTs are initialized so the 64KB of CPU address space is simply mapped to the first 64KB of system RAM. The "boot from flash" MLUTs are initialized to be the same, except that the last bank of CPU address space (`$E000` -- `$FFFF`) is mapped to the last bank of flash memory (`$07E000` -- `$07FFFF`). After the MLUTs are initialized, the F256 checks to see which of the two sets of MLUTs should be used and enables them. The memory MLUTs that are not selected are completely ignored. See {figref}`lut_choice` to see how the MLUTs are related and how they are initialized on power up.

```{figure} images/MemoryLUTSelection.*
:name: fig:lut_choice
:scale: 65%

MMU boot configuration
```

How the F256 decides which set of MLUTs to use depends upon the model. For the F256jr RevB, there is a jumper that can be used to choose between boot from flash or boot from RAM. For the F256jr RevA (the early prototype board) and the F256k, the choice is made through a command sent over the USB debug port.

```{note}
the memory MLUTs are really just tables stored in RAM in the TinyVicky chip, and apart from the power-up initialization, TinyVicky does not change the MLUTs except when directed by a program. Pressing the RESET button does not re-initialize the MLUTs. This means that a program should not assume the MLUTs are set to any particular value on reset, unless the operating system is initializing the MLUTs. A program running as an operating system or even just taking complete control over the board should always initialize the MLUTs to the values it needs as one of its first tasks. Of course, a complete power cycle of the board will reset the MLUTs, but a program will not always be starting from a complete power cycle.
```
