# Tracking time

## Interval timers

The F256 provides two 24-bit timers. The two timers work on different clocks: timer 0 works off the video dot clock (25.175 MHz), while timer 1 works off the start-of-frame timing (either 60 Hz or 70 Hz, depending on the resolution). The timers have a few features in how they time things:

- they can count up from `0` or down from a starting value

- they can be set to trigger an interrupt on a specific value

- they can either reload a start value or reset the value to `0` on reaching the target value

```{table} Timer registers
:name: tab:timer_reg
:class: cell-spans

| Address |  R/W  |     Name     |   7    |   6   |   5   |   4   |   3   |   2   |   1   |   0   |
| :-----: | :---: | :----------: | :----: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `D650`  |   W   |   `T0_CTR`   |  ---   |  ---  |   >   |   >   |  UP   |  LD   |  CLR  |  EN   |
| `D650`  |   R   |  `T0_STAT`   |  ---   |   >   |   >   |   >   |   >   |   >   |   >   |  EQ   |
| `D651`  |  R/W  |   `T0_VAL`   |   V7   |  V6   |  V5   |  V4   |  V3   |  V2   |  V1   |  V0   |
| `D652`  |  R/W  |      ^^      |  V15   |  V14  |  V13  |  V12  |  V11  |  V10  |  V9   |  V8   |
| `D653`  |  R/W  |      ^^      |  V23   |  V22  |  V21  |  V20  |  V19  |  V18  |  V7   |  V6   |
| `D654`  |  R/W  | `T0_CMP_CTR` |  ---   |   >   |   >   |   >   |   >   |   >   | RELD  | RECLR |
| `D655`  |  R/W  |   `T0_CMP`   |   C7   |  C6   |  C5   |  C4   |  C3   |  C2   |  C1   |  C0   |
| `D656`  |  R/W  |      ^^      |  C15   |  C14  |  C13  |  C12  |  C11  |  C10  |  C9   |  C8   |
| `D657`  |  R/W  |      ^^      |  C23   |  C22  |  C21  |  C20  |  C19  |  C18  |  C17  |  C16  |
| `D658`  |   W   |   `T1_CTR`   | INT_EN |  ---  |   >   |   >   |  UP   |  LD   |  CLR  |  EN   |
| `D658`  |   R   |  `T1_STAT`   |  ---   |   >   |   >   |   >   |   >   |   >   |   >   |  EQ   |
| `D659`  |  R/W  |   `T1_VAL`   |   V7   |  V6   |  V5   |  V4   |  V3   |  V2   |  V1   |  V0   |
| `D65A`  |  R/W  |      ^^      |  V15   |  V14  |  V13  |  V12  |  V11  |  V10  |  V9   |  V8   |
| `D65B`  |  R/W  |      ^^      |  V23   |  V22  |  V21  |  V20  |  V19  |  V18  |  V7   |  V6   |
| `D65C`  |  R/W  | `T1_CMP_CTR` |  ---   |   >   |   >   |   >   |   >   |   >   | RELD  | RECLR |
| `D65D`  |  R/W  |   `T1_CMP`   |   C7   |  C6   |  C5   |  C4   |  C3   |  C2   |  C1   |  C0   |
| `D65E`  |  R/W  |      ^^      |  C15   |  C14  |  C13  |  C12  |  C11  |  C10  |  C9   |  C8   |
| `D65F`  |  R/W  |      ^^      |  C23   |  C22  |  C21  |  C20  |  C19  |  C18  |  C17  |  C16  |
```

There are five registers for each timer:

`CTR`
: the master control register for the timer. There are five flags:

   UP
   : if set, the timer will count up. If clear, it will count down.

   CLR
   : if set, the timer will reset to `0`

   LD
   : if set, the timer will be set to the last value written to `VAL`

   EN
   : if set, the timer will count clock ticks

`STAT`
: this register (read on the same address as `CTR`) has just one flag EQ, which indicates if the timer has reached the target value

`VAL`
: when read, gives the current value of the timer. When written, sets the value to use when loading the timer.

`CMP_CTR`
: this register contains two flags to control what happens when the target value is reached. When RECLR is set, the timer will return to `0` on reaching the target value. When RELD is set, the timer will be set to the last value written to `VAL`.

`CMP`
: this register contains the target value for comparison

## Real time clock

For programs needing to keep track of time, F256 provides a real time clock chip (RTC), the bq4802. This chip, keeps track of the year (including century), month, day, hour (in 12 or 24 hour mode), minute, and second. The coin cell battery on the F256 motherboard is to provide power to the RTC so it can continue tracking time even when the F256 is turned off or unplugged. Additionally, the RTC can send interrupts to the CPU, either periodically or at a specific time.

The RTC is relatively straightforward to use, but one potentially tricky thing to keep in mind is that there is a specific procedure to follow when reading or writing the date-time. As well as the registers the CPU can access, the RTC has internal registers which are constantly updating as time progresses. Normally, the internal registers update their external counterparts, but this should not be allowed to happen while the CPU is getting or setting the externally facing registers. So, to access the external registers, the program must first disable the automatic updates to the external registers. Then it can read or write the external registers. Then it can re-enable the automatic updates. If the program has changed the registers, when updates are re-enabled the data in the external registers will be sent to the internal registers in one action. This keeps the time information consistent.

```{table} Real time clock registers
:name: tab:rtc_registers
:class: cell-spans

| Address |  R/W  |     Name      |         7         |        6         |       5        |        4        |        3         |         2         |   1   |   0   |
| :-----: | :---: | :-----------: | :---------------: | :--------------: | :------------: | :-------------: | :--------------: | :---------------: | :---: | :---: |
| `$D690` |  R/W  |    Seconds    |        `0`        | second 10s digit |       >        |        >        | second 1s digit  |         >         |   >   |   >   |
| `$D691` |  R/W  | Seconds Alarm |        `0`        | second 10s digit |       >        |        >        | second 1s digit  |         >         |   >   |   >   |
| `$D692` |  R/W  |    Minutes    |        `0`        | minute 10s digit |       >        |        >        | minute 1s digit  |         >         |   >   |   >   |
| `$D693` |  R/W  | Minutes Alarm |        `0`        | minute 10s digit |       >        |        >        | minute 1s digit  |         >         |   >   |   >   |
| `$D694` |  R/W  |     Hours     |       AM/PM       |       `0`        | hour 10s digit |        >        |  hour 1s digit   |         >         |   >   |   >   |
| `$D695` |  R/W  |  Hours Alarm  |       AM/PM       |       `0`        | hour 10s digit |        >        |  hour 1s digit   |         >         |   >   |   >   |
| `$D696` |  R/W  |     Days      |        `0`        |       `0`        | day 10s digit  |        >        |   day 1s digit   |         >         |   >   |   >   |
| `$D697` |  R/W  |  Days Alarm   |        `0`        |       `0`        | day 10s digit  |        >        |   day 1s digit   |         >         |   >   |   >   |
| `$D698` |  R/W  |  Day of Week  |        `0`        |       `0`        |      `0`       |       `0`       |       `0`        | day of week digit |   >   |   >   |
| `$D699` |  R/W  |     Month     |        `0`        |       `0`        |      `0`       | month 10s digit |  month 1s digit  |         >         |   >   |   >   |
| `$D69A` |  R/W  |     Year      |  year 10s digit   |        >         |       >        |        >        |  year 1s digit   |         >         |   >   |   >   |
| `$D69B` |  R/W  |     Rates     |        `0`        |        WD        |       >        |        >        |        RS        |         >         |   >   |   >   |
| `$D69C` |  R/W  |    Enables    |        `0`        |       `0`        |      `0`       |       `0`       |       AIE        |        PIE        | PWRIE |  ABE  |
| `$D69D` |  R/W  |     Flags     |        `0`        |       `0`        |      `0`       |       `0`       |        AF        |        PF         | PWRF  |  BVF  |
| `$D69E` |  R/W  |    Control    |        `0`        |       `0`        |      `0`       |       `0`       |       UTI        |       STOP        | 12/24 |  DSE  |
| `$D69F` |  R/W  |    Century    | century 10s digit |        >         |       >        |        >        | century 1s digit |         >         |   >   |   >   |
```

There are 16 registers for the RTC (see {tableref}`rtc_registers`). There is a register each for century, year, month, day of the week (*i.e.* Sunday-Saturday), day, hour, minute, and second. Each one is expressed in binary-coded-decimal, meaning the lower four bits are the ones digit (`0-9`), and the upper bits are the 10s digit. In most cases, the upper digit is limited (*e.g.* seconds and minutes can only have `0-5` as the tens digit). For seconds, minutes, hours, and day there is a separate alarm register, which will be described later. Finally, there are the four registers for rates, enabled, flags, and control:

The Enables register has four separate enable bits:

AIE
: if set (`1`), the alarm interrupt will be enabled. The RTC will raise an interrupt when the current time matches the time specified in the alarm registers.

PIE
: if set (`1`), the RTC will raise an interrupt periodically, where the period is specified by the RS field.

PWRIE
: if set (`1`), the RTC will raise an interrupt on a power failure (not relevant to the F256).

ABE
: if set (`1`), the RTC will allow alarm interrupts when on battery backup (not relevant to the F256).

The Flags register has four separate flags, which generally reflect why an interrupt was raised:

AF
: if set (`1`), the alarm was triggered

PF
: if set (`1`), the periodic interrupt was triggered

PWRF
: if set (`1`), the power failure interrupt was triggered

BVF
: if set (`1`), the battery voltage is within safe range. If clear (`0`), the battery voltage is low, and the time may be invalid.

The Control register has four bits which change how the RTC operates:

UTI
: if set (`1`), the update of the externally facing registers by the internal timers is inhibited. In order to read or write those registers, the program must first set UTI and then clear it when done.

STOP
: this bit allows for a battery saving feature. If it is clear (`0`) before the system is powered down, it will avoid draining the battery and may stop tracking the time. If it is set (`1`), it will keep using the battery as long as possible.

12/24
: sets whether the RTC is using 12 or 24 hour accounting.

DSE
: if set (`1`), daylight savings is in effect.

The Rates register controls the watchdog timer and the periodic interrupt. The watchdog timer is not really relevant to the F256, but it monitors for activity and raises an interrupt if activity has not been seen within a certain amount of time (specified by the WD field). The periodic interrupt will be raised repeatedly, the period of which is set by the RS field (see {tableref}`rtc_rs`).

```{table} RTC periodic interrupt rates
:name: tab:rtc_rs

|  RS3  |  RS2  |  RS1  |  RS0  |   Period    |
| :---: | :---: | :---: | :---: | :---------: |
|  `0`  |  `0`  |  `0`  |  `0`  |    None     |
|  `0`  |  `0`  |  `0`  |  `1`  | 30.5175 μs  |
|  `0`  |  `0`  |  `1`  |  `0`  |  61.035 μs  |
|  `0`  |  `0`  |  `1`  |  `1`  | 122.070 μs  |
|  `0`  |  `1`  |  `0`  |  `0`  | 244.141 μs  |
|  `0`  |  `1`  |  `0`  |  `1`  | 488.281 μs  |
|  `0`  |  `1`  |  `1`  |  `0`  | 976.5625 μs |
|  `0`  |  `1`  |  `1`  |  `1`  | 1.95315 ms  |
|  `1`  |  `0`  |  `0`  |  `0`  | 3.90625 ms  |
|  `1`  |  `0`  |  `0`  |  `1`  |  7.8125 ms  |
|  `1`  |  `0`  |  `1`  |  `0`  |  15.625 ms  |
|  `1`  |  `0`  |  `1`  |  `1`  |  31.25 ms   |
|  `1`  |  `1`  |  `0`  |  `0`  |   62.5 ms   |
|  `1`  |  `1`  |  `0`  |  `1`  |   125 ms    |
|  `1`  |  `1`  |  `1`  |  `0`  |   250 ms    |
|  `1`  |  `1`  |  `1`  |  `1`  |   500 ms    |
```

(ex:display-time)=
### Display the time

In this example, we will read the time from the real time clock chip and print it out to the screen in *hh:mm:ss* format. The basic procedure is fairly simple: first the code disables the update of the transfer registers, then the code reads the hours and prints them, then the code reads the minutes and prints them, then the code fetches the seconds and prints them. Finally, the code re-enables the update of the transfer registers by dropping the UTI flag.

NOTE: This code resets the MMU I/O page to 0 before it tries to read from the clock chip. This is just to allow for the possibility of the kernel routines changing the I/O page without restoring it to 0.

```64tass
ok_cint = $FF81							; OpenKernal call to initialize the screen
ok_cout = $FFD2							; OpenKernal call to print the character code in A

RTC_SECS = $D690						; RTC Seconds register
RTC_MINS = $D692						; RTC Minutes register
RTC_HOURS = $D694						; RTC Hours register

RTC_CTRL = $D96E						; RTC Control register
RTC_24HR = $02							; 12/24 hour flag (1 = 24 Hr, 0 = 12 Hr)
RTC_STOP = $04							; 0 = STOP when power off, 1 = run from battery when power off
RTC_UTI = $08							; Update Transfer Inhibit

start:      jsr ok_cint                 ; Initialize the text screen

            stz MMU_IO_CTRL             ; Make sure we're on I/O page 0

            lda RTC_CTRL                ; Stop the update of the RTC registers
            ora #RTC_UTI | RTC_24HR
            sta RTC_CTRL

            stz MMU_IO_CTRL				; Make sure we're on I/O page 0

            lda RTC_HOURS               ; Print the hours
            jsr putbcd

            lda #':'
            jsr ok_cout

            stz MMU_IO_CTRL				; Make sure we're on I/O page 0

            lda RTC_MINS                ; Print the minutes
            jsr putbcd

            lda #':'
            jsr ok_cout

            stz MMU_IO_CTRL				; Make sure we're on I/O page 0

            lda RTC_SECS                ; Print the seconds
            jsr putbcd

            stz MMU_IO_CTRL				; Make sure we're on I/O page 0

            lda RTC_CTRL                ; Reenable the update of the registers
            and #~RTC_UTI
            sta RTC_CTRL
```

Since the time registers of the clock chip are encoded in binary-coded-decimal, printing is relatively straightforward, and is handled by a simple `putbcd` subroutine:

```64tass
;
; Print a BCD number to the screen
;
putbcd:     pha                         ; Save the number
            and #$F0                    ; Isolate the upper digit
            lsr a
            lsr a
            lsr a
            lsr a

            clc                         ; Convert to ASCII
            adc #'0'
            jsr ok_cout                 ; And print

            pla                         ; Get the full number back
            and #$0F                    ; Isolate the lower digit

            clc                         ; Convert to ASCII
            adc #'0'
            jsr ok_cout                 ; And print

            rts
```
