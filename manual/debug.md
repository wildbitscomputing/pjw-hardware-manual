# Using the Debug Port

One of the ways to get software and data onto the F256 is through the USB debug port. The debug port uses a USB serial protocol to allow a host computer to issue commands to the F256. These commands allow the host computer to stop and start the CPU, write to memory, read from memory, erase the flash memory, and reprogram the flash memory. With this port, it is possible to load a program and its data directly into the F256's memory and start it running. It is also possible to examine the F256's memory to see what state a program has left it in.

Three are three main tools available to provide user access to the debug port:

Foenix IDE
: A full-featured emulator and development tool for the Foenix line of computers. Among the many tools provided by the IDE is a built-in GUI tool to upload and download data to the F256 and program the flash. The main limitation of the IDE is that it was written in .NET and uses features that are available under the Windows API.

Foenix Uploader Tool
: A stand-alone version of just the uploader tool from the Foenix IDE. This tool is more limited (it may only support binary files) and is tailored to specific machines.

FoenixMgr
: A script written in Python 3 which provides command line access on the host computer to the debug port. It supports files in Intel HEX, Motorola SREC, raw binary, PGX, and PGZ files. It should run on any computer or operating system that can run Python 3 and provide sufficient access to USB serial interfaces. It runs under Windows and Linux definitely and may be able to run under Mac OS X eventually.

## Debug Protocol

The USB debug port is accessed over the USB Serial protocol. Data is sent from the host computer to the F256 using data packets, each one of which is a command. The general process is:

1. Host PC sends the command to enter debug mode
1. The F256 replies
1. Host PC sends a command packet
1. The F256 replies
1. The host repeats from step 3 until finished
1. Host PC send the command to exit debug mode
1. The F256 replies and sends a reset signal to the CPU

### Command Packets

The commands sent from the host PC are in the form of command packets show in table {numref}`%s <tab:debug_cmd_packet>`. The command codes themselves are listed in table {numref}`%s <tab:debug_commands>`. The F256 will respond to each command packet with a response packet as shown in table {numref}`%s <tab:debug_resp_packet>`. The size of a packet can vary depending on the command. Some commands and responses include no actual data payload bytes. Others will transfer actual data and will include however many bytes of payload are needed.

Each command and response packet includes an LRC check byte, which is simply the exclusive or of all the bytes in the packet, except for the LRC value itself. This provides only rudimentary error checking, but the connection itself is generally pretty reliable, so more sophisticated error checking is really not needed.

<!--
\begin{table}[ht]
    \begin{center}
        \begin{tabular}{|c|c|l|} \hline
            Offset & Size & Name \\ \hline\hline
            0 & 1 & Command sync byte\\ \hline
            1 & 1 & Command byte \\ \hline
            2 & 3 & Address \\ \hline
            5 & 2 & Length \\ \hline
            7 & $n$ & Payload \\ \hline
            $7 + n$ & 1 & LRC check byte\\ \hline
        \end{tabular}
    \end{center}
    \caption{USB Debug Port Command Packet}
    \label{tab:debug_cmd_packet}
\end{table}
-->

Command sync byte
: This is always `0x55` and signals the start of a command packet

Command byte
: This byte specifies what command is being sent (see table: {numref}`%s <tab:debug_commands>`)

Address
: This is a three byte, big-endian integer that provides the address relevant to the command. For a write command, it is the address of the first block of memory to receive data. For a read command, it is the address of the first byte of memory to read. For the program flash command, it is the address of the first byte of data to write to flash.

Length
: This is the number of bytes to transfer. For a write command, it is the number of bytes to be sent to the F256 and will be control the size of the payload section of the write command packet. For the read command, it is the number of bytes to read from the F256 and will control the size of the payload section of the response packet (the payload section of the read command packet is empty).

Payload
: This is an option section of the packet that contains the actual data to transfer between the host PC and the F256.

LRC check byte
: This byte provides for simple error checking on the packet transmission.

### Response Packets

Response packets follow the same general structure as a command packet (see table {numref}`%s <tab:debug_resp_packet>`):

<!--
\begin{table}[ht]
    \begin{center}
        \begin{tabular}{|c|c|l|} \hline
            Offset & Size & Purpose \\ \hline\hline
            0 & 1 & Response sync byte (\verb+0xAA+)\\ \hline
            1 & 2 & Status bytes \\ \hline
            3 & $m$ & Payload \\ \hline
            $3 + m$ & 1 & LRC check byte \\ \hline
        \end{tabular}
    \end{center}
    \caption{USB Debug Port Reponse Packet}
    \label{tab:debug_resp_packet}
\end{table}
-->

Response sync byte
: This is always `0xAA` and signals the start of a response packet

Status bytes
: These two bytes contain the status codes for the success or failure of the command

Payload
: This is an option section of the packet that contains the actual data to transfer between the host PC and the F256.

LRC check byte
: This byte provides for simple error checking on the packet transmission.

<!--
\begin{table}[ht]
    \begin{center}
        \begin{tabular}{|c|l|} \hline
            Command & Purpose \\ \hline\hline
            \verb+0x80+ & Enter debug mode \\ \hline
            \verb+0x81+ & Exit debug mode (resets CPU)\\ \hline
            \verb+0x00+ & Read a block of data from the \jr\ to the host PC \\ \hline
            \verb+0x01+ & Write a block of data to RAM on the \jr \\ \hline
            \verb+0x10+ & Program flash memory from data in \jr's RAM \\ \hline
            \verb+0x11+ & Erase flash memory \\ \hline
            \verb+0x12+ & Erase flash sector \\ \hline
            \verb+0x13+ & Program flash sector \\ \hline
            \verb+0x90+ & Set the MMU to boot in RAM (\fjr\ Rev A, or \fk\ only) \\ \hline
            \verb+0x91+ & Set the MMU to boot in flash (\fjr\ Rev A, or \fk\ only) \\ \hline
            \verb+0xFE+ & Fetch the revision number of the debug interface \\ \hline
        \end{tabular}
    \end{center}
    \caption{USB Debug Port Commands}
    \label{tab:debug_commands}
\end{table}
-->

## Flash Sectors

Individual blocks or sectors of flash may be erased or programmed without affecting the rest of flash memory. This can be done through the commands `0x12` to erase flash sectors and `0x13` to program them from RAM. The packets for sectors are a little different from the others. The main difference is that third byte of the packet (ordinarily the high byte of the address) is the number of the sector to program, and addresses are limited to 16-bits. Each sector is a 4KB block, with 0 being the first 4KB of flash, 1 being the second 4KB of flash, and so on.

The flash of the F256 has a limitation that the smallest block of flash that can be erased is 8KB, so when erasing sectors, two sectors must be erased, not just one. And the sector pairs must be aligned to 8KB. So sector 0 and sector 1 would be erased together, but not sector 1 and sector 2 (although sectors 0 -- 3 would be fine).

Programming flash sectors has no such limitation (it is fine to flash just a 4KB block). However, for simplicity's sake, it would probably be best for any program directly accessing the debug port to limit erasing and programming to 8KB blocks. Programming the flash sectors does have a limitation: since the address is limited to 16-bits, the data can only be stored in the first 64KB of the 512KB system RAM.
