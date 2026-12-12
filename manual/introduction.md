# Introduction

This manual is meant to be a thorough introduction to the various hardware features of the F256. In it, I will attempt to explain each of the major subsystems of the F256 and provide simple but practical examples of their use.

One thing this manual will not provide is a tutorial in programming the 65C02 processor at the heart of the F256. There are plenty of excellent books and videos explaining how the processor works and how to do assembly programming. While examples will generally be written in assembly, I will try to annotate them fully so that what is happening is very clear even to the novice assembly language coder.

There are two models of F256 available: the F256jr, and the F256k. The F256jr is a single board computer, designed to fit within a mini-ITX case, that requires a separate PS/2 keyboard. The F256k is a complete system with a case and a built-in custom keyboard. The two versions do have differences but are mostly compatible. Differences between the systems will be clearly noted.

Several of chapters in this manual include example assembly code to show how the various features of the F256 work. While the code included in the text should be executable, the complete examples can be found on the Github repository that hosts the manual itself. Most of the examples are able to run on their own, but a few of them expect there to be some sort of operating system providing text display routines compatible with the old Commodore kernel. The examples were all written on a machine using OpenKERNAL, which was written for the F256, but really anything that provides the CINT and CHROUT calls should work fine. Of course, the examples could be tweaked without too much trouble to run on essentially any operating system.

### A Note on Notation

Important side notes are called out with a black bar in the margin. These notes generally call out key differences between the different versions of the F256 and may have some important considerations for programs targeting multiple platforms.

Example code in this manual is presented as assembly language. While the code is fairly generic 65C02 assembly code, the code was tested using the 64TASS assembler, and there are aspects of its syntax that are worth explaining.

- Numeric literals are in decimal unless prefixed by the dollar sign (\$)
- There are several math and logical operators that can be used to calculate a numeric literal value at assembly time: `+` adds numbers, `-` subtracts, `*` multiplies, `|` calculates the bitwise OR of two values, and `~` computes the bitwise NOT or negation of a value.
- The `.byte` directive stores a set of 8-bit values into the assembled code. The directive takes a list of values puts them into the assembled code as bytes.
- The `.word` directive stores a set of 16-bit values into the assembled code. The directive takes a list of values and treats them as 16-bit (even if they are less than 256).
- There are special operators for selecting specific bit ranges from a number to allow the assembly code to write the number byte-by-byte. The less than character (`<`) selects bits 0--7. The greater than character (`>`) selects bits 8--15. The back tick character (`` ` ``) selects bits 16--23. For example:

```
    SAMPLE = $123456

    lda #<SAMPLE
    sta $0800           ; Store $56 to $0800
    lda #>SAMPLE
    sta $0801           ; Store $34 to $0801
    lda #`SAMPLE
    sta $0802           ; Store $12 to $0802
```

## About the Machine

### F256jr Ports

The connectors of the back of the F256jr from left to right are (see figure: {numref}`%s <fig:rear>`):

Audio Line Out
: the stereo audio output. These are standard RCA style line level outputs.

SD Card Slot
: for standard SD cards for storage of files and programs.

DVI Monitor Port
: for output to your monitor. This can be connected to the DVI input of a monitor or run through a simple DVI-VGA connector to use with an older VGA input.

IEC Serial Port
: supports the Commodore serial bus. A Commodore disk drive (1541, 1571, 1581, *etc.*), a Commodore compatible serial printer, or other device supporting the Commodore serial bus can be connected here.

<!--
\begin{figure}[ht]
    \begin{center}
        \includegraphics[scale=0.75]{images/f256_render_annotated_back.pdf}
    \end{center}
    \caption{F256jr Rear Connectors}
    \label{fig:rear}
\end{figure}
-->

The top of the F256jr board has several connectors and other features that should be explained (see figure: {numref}`%s <fig:top>`):

Power In
: this is a standard ITX/ATX style power connector. Pretty much any PC power supply should work here, and a Pico-ATX style power adapter is more than sufficient.

Debug USB Port
: this provides access to the debug interface of the F256 for a desktop computer. You can use it to upload data to the F256's memory or examine the memory. There is a Mini USB B connector on the board, but there is also a header that can be used to connect the USB jack on some cases to the board.

Case Buttons and LEDs
: this collection of headers is used to connect the power and reset button from the case as well as the power LED and SD access LED.

Joystick Ports
: these connectors allow you to plug in Atari style joysticks

DIP Switches
: these switches allow you to manage certain aspects of the F256. In particular, you can control gamma correction and some boot options, depending on the kernel installed.

Stereo SIDs
: out of the box, these will be bare sockets, but they are where you would install your SID chips or SID emulators. The sockets support the original 6581, the lower voltage 8581, and the different replacements like the SwinSID, ARMSID, and BackSID.

Wi-Fi Module
: this optional module works with the built-in serial port to allow for Wi-Fi access, if a program or operating system supports it.

RS-232 Port
: this IDC header works with a standard IDC to DE-9 adapter cable to provide an RS-232 serial port. The same serial port is used for this port as is used by the Wi-Fi module, so only one of the two can be used at a time.

GPIO
: this header provides access to the I/O pins of the WDC65C22 VIA. The pin assignments are compatible with the Commodore C64 keyboard connector.

Expansion Port
: for future expansion. This is a PCI-E style connector with a custom pinout. In the future, it might be used for memory expansion or other devices.

Clock Battery
: this CR2032 cell holder provides power for the real time clock chip.

FPGA JTAG Port
: this connector is used to apply any future updates to the FPGA. A special adapter would need to be used to connect to this port.

Gamepad Ports
: this header provides access for an NES or SNES style gameport interface.

Case Audio Port
: this header provides access to the headphone and microphone signals to connect to a PC case.

Headphone Out
: this is a standard headphone adapter port that can be used if the case does not provide headphone output.

<!--
\begin{figure}[ht]
    \begin{center}
        \includegraphics[scale=0.55]{images/f256_render_annotated_top.pdf}
    \end{center}
    \caption{F256jr Top View}
    \label{fig:top}
\end{figure}
-->

### F256k Ports

The connectors of the back of the F256k from left to right are (see figure: {numref}`%s <fig:rear_k>`):

Power Jack
: The F256k requires a 12 volt DC power supply that can provide at least 2 amps. They are available from several suppliers and should be readily available. The connector needed is a 2.5mm barrel plug with a center-positive connection (*i.e.* the outer sleave is ground).

USB Debug Port
: provides the debug interface through USB

PS/2 Mouse Port
: provides the PS/2 interface for a mouse

FNX4N4S Adapter Port
: provides the connections for NES style gamepads, through FNX4N4S adapter module

IEC Serial Port
: supports the Commodore serial bus. A Commodore disk drive (1541, 1571, 1581, *etc.*), a Commodore compatible serial printer, or other device supporting the Commodore serial bus can be connected here.

DVI Monitor Port
: for output to your monitor. This can be connected to the DVI input of a monitor or run through a simple DVI-VGA connector to use with an older VGA input.

RS-232 Port
: provides a standard RS-232 serial interface

Headphone Port
: a standard jack for headphones

Audio Line Out
: the stereo audio output. These are standard RCA style line level outputs.

<!--
\begin{figure}[ht]
    \begin{center}
        \includegraphics[scale=0.75]{images/f256k_back_annotated.pdf}
    \end{center}
    \caption{F256k Rear Connectors}
    \label{fig:rear_k}
\end{figure}
-->

The top of the F256k board contains a few connectors and jumpers (see figure {numref}`%s <fig:top_k>`). Note that, for the F256k, the JTAG port and DIP switches that are on top of the F256jr board are on the bottom side of the F256k, and they are accessible without removing the board from the case.

Audio Line-input
: this three pin header provides an stereo audio line level input for the CODEC.

Wi-Fi Module
: this optional module works with the built-in serial port to allow for Wi-Fi access, if a program or operating system supports it.

Serial Device Selectors
: these two three pin headers allow the system to use either the RS-232 port on the back of the board for serial I/O or the optional Wi-Fi module.

Expansion Port
: for future expansion. This is a PCI-E style connector with a custom pinout. In the future, it might be used for memory expansion or other devices.

Clock Battery
: this CR2032 cell holder provides power for the real time clock chip.

Atari Style Joysticks
: two DE-9 connectors (accessible through the side of the case) provide access for Atari style joysticks.

<!--
\begin{figure}[ht]
    \begin{center}
        \includegraphics[scale=0.55]{images/f256k_top_annotated.pdf}
    \end{center}
    \caption{F256k Top View}
    \label{fig:top_k}
\end{figure}
-->

### System Architecture

For being so small, the F256 has a lot of components to it, so it is worth mapping out the over all structure of the computer. One of the main things to note is that most of what makes the F256 the F256 is the FPGA TinyVicky. TinyVicky provides the MMU, the various text and graphics engines, most of the I/O devices, controllers for the sound chips, and the controller for the 512KB of SRAM. The CPU, VIA, RTC, flash memory, and expansion RAM are separate from TinyVicky, although TinyVicky is still responsible for translating CPU addresses to the appropriate chip selection logic and bank selection. One of the most important aspects of this architecture is that, while the first 512KB of SRAM is accessible to both the CPU and TinyVicky, TinyVicky cannot access the data in the flash or in any expansion RAM.

<!--
\begin{figure}[ht]
    \begin{center}
        \includegraphics[scale=0.55]{images/f256jr_layout.pdf}
    \end{center}
    \caption{F256jr Internal Architecture}
    \label{fig:arch}
\end{figure}
-->

<!--
\begin{figure}[ht]
    \begin{center}
        \includegraphics[scale=0.55]{images/f256k_layout.pdf}
    \end{center}
    \caption{F256k Internal Architecture}
    \label{fig:f256k_arch}
\end{figure}
-->
