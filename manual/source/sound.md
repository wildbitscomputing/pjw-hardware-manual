# Sound

The F256 line has a couple of sound chips, which chips are present depends upon the model. All of the machines have built-in the SN76489 (called the "PSG" here), which was used by many vintage machines including the TI99/4A, the BBC Micro, the IBM PCjr, and the Tandy 1000. The PSG chips on the F256 are actually implemented as part of the TinyVicky FPGA. The F256jr also has two sockets on the board that may be populated with SID chips (either the original 6581, the later 8580, or any of the new FPGA replacements). The F256k implements these SID chips in the FPGA but also includes a physical OPL3 chip on the board.

## CODEC

The F256 (and indeed all the Foenix computers up to this point) makes use of a WM8776 CODEC chip. You can think of the CODEC as the central switchboard for audio on the F256. The CODEC chip has inputs for several audio channels (both analog and digital), and each audio device on the F256 is routed to an input on the CODEC. The CODEC then has outputs for audio line level and headphones. The CODEC will convert analog inputs to digital, mix all the audio inputs according to its settings, and then convert the resulting digital audio to analog and drive the outputs. With the CODEC, you can turn on and off the various input channels, control the volume, and mute or enable the different outputs.

The CODEC is a rather complex chip with many features, and the full details are really beyond the scope of this document. Most programs for the F256 will not need to use it or will only use it in very specific ways. Therefore, this document will really just show how to access it and initialize it and then leave a reference to the data sheet for the chip that has the complete data on the chip.

Raw access to the CODEC chip is fairly complex. Fortunately, the FPGA on the F256 provides three registers to simply access for programs. The FPGA takes care of the actual timing of transmitting data to the CODEC, serializing the data correctly, and so on. All the program needs to know about are the correct format for the 16-bit command words that are sent to the CODEC, and then a status register to monitor.

The CODEC commands are based around a number of registers. Each command is really just writing values to those registers. The command words are 16-bits wide, with the 7 most significant bits being the number of the register to write, and the 9 least significant bits being the data to write. For instance, there is a register to enable and disable the headphone output. Bit 0 of the register controls whether or not the headphone output is enabled (`0` = enabled, `1` = disabled). The register number is 13. So, to disable the output on the headphones, we would need to write `000000001` to register 13. The register number in binary is `0001101`, So the command word we would need to send is `0001101000000001` or `$1A01`.

The registers for the CODEC on the F256 are shown in {tableref}`codec_registers`.

```{table} CODEC control registers
:name: tab:codec_registers
:class: cell-spans

| Address |  R/W  |   7   |   6   |   5   |   4   |   3   |   2   |   1   |   0   | Purpose      |
| :-----: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | ------------ |
| `$D620` |   W   |  D7   |  D6   |  D5   |  D4   |  D3   |  D2   |  D1   |  D0   | Command Low  |
| `$D621` |   W   |  R6   |  R5   |  R4   |  R3   |  R2   |  R1   |  R0   |  D8   | Command High |
| `$D622` |   R   |   X   |   >   |   >   |   >   |   >   |   >   |   >   | BUSY  | Status       |
| `$D622` |   W   |   X   |   >   |   >   |   >   |   >   |   >   |   >   | START | Control      |
```

Bit 0 of the status/control register both triggers sending the command (on a write) and indicates if the CODEC is busy receiving a command (writing a `1` triggers the sending of the command, reading a `1` indicates that the CODEC is busy).

So to mute the headphones, we would issue the following:

```64tass
wait:  lda $D622    ; Wait for the CODEC to be ready
       and #$01
       cmp #$01
       beq wait     ; Bit 0 = 1, CODEC is still busy... keep waiting

       lda #$01     ; Set command to %0001101000000001, or R13 <- 000000001
       sta $D620
       lda #$1A
       sta $D621

       lda #$01     ; Trigger the transmission of the command to the CODEC
       sta $D622
```

## Using the PSGs

The F256 has support for dual SN76489 (PSG) sound chips, emulated in the FPGA. The SN76489 was used in several vintage machines, including the TI-99/4A, BBC Micro, IBM PCjr, and Tandy 1000. The chip provides three independent square-wave tone generators and a single noise generator. Each tone generator can produce tones of several frequencies in 16 different volume levels. The noise generator can produce two different types of noise in three different tones at 16 different volume levels.

Access to each PSG is through a single memory address, but that single address allows the CPU to write a value to eight different internal registers. For each tone generator, there is a ten bit frequency (which takes two bytes to set), and a four bit "attenuation" or volume level. For the noise generator, there is a noise control register and a noise attenuation register.

```{table} SN76489 channel registers
:name: tab:psg_registers

|  R2   |  R1   |  R0   | Channel | Purpose     |
| :---: | :---: | :---: | :-----: | ----------- |
|  `0`  |  `0`  |  `0`  | Tone 1  | Frequency   |
|  `0`  |  `0`  |  `1`  | Tone 1  | Attenuation |
|  `0`  |  `1`  |  `0`  | Tone 2  | Frequency   |
|  `0`  |  `1`  |  `1`  | Tone 2  | Attenuation |
|  `1`  |  `0`  |  `0`  | Tone 3  | Frequency   |
|  `1`  |  `0`  |  `1`  | Tone 3  | Attenuation |
|  `1`  |  `1`  |  `0`  |  Noise  | Control     |
|  `1`  |  `1`  |  `1`  |  Noise  | Attenuation |
```

There are four basic formats of bytes that can be written to the port, as shown in {tableref}`psg_commands`.

```{table} SN76489 command formats
:name: tab:psg_commands

|  D7   |  D6   |  D5   |  D4   |  D3   |  D2   |  D1   |  D0   | Purpose                                           |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | ------------------------------------------------- |
|  `1`  |  R2   |  R1   |  R0   |  F3   |  F2   |  F1   |  F0   | Set the low four bits of the frequency            |
|  `0`  |   X   |  F9   |  F8   |  F7   |  F6   |  F5   |  F4   | Set the high six bits of the frequency            |
|  `1`  |  `1`  |  `1`  |  `0`  |   X   |  FB   |  F1   |  F0   | Set the type and frequency of the noise generator |
|  `1`  |  R2   |  R1   |  R0   |  A3   |  A2   |  A1   |  A0   | Set the attenuation (four bits)                   |
```

Note: there is a PSG sound device for the left stereo channel and one for the right. The left channel PSG can be accessed at `$D600`, and the right channel at `$D610`. Both are in I/O page 0. There is also a sound "device" for managing the left and right PSGs together, which starts at `$D608`. The combined registers work in the same way as the left and right PSGs. Writing to the combined registers is equivalent to writing to the left and right channel registers simultaneously.

The PSGs can be used with their outputs mixed in one of two modes. They can either be used as independent 4 voice stereo sound (one PSG on the left and one on the right), or they can be used as 8 voice monaural sound (both PSGs are routed to both left and right sound channels). This is controlled by the PSG_ST flag in the system control registers (see {tableref}`sys_ctrl_reg`).

### Attenuation

All the channels support attenuation or volume control. The PSG expresses the loudness of the sound with how much it is attenuated or dampened. Therefore, an attenuation of `0` will be the loudest sound, while an attenuation of `15` will make the channel silent.

### Tones

Each of the three sound channels generates simple square waves. The frequency generated depends upon the system clock driving the chip and the number provided in the frequency register. The relationship is:

```{math}
f = \frac{C}{32n}
```

where *f* is the frequency produced, *C* is the system clock, and *n* is the number provided in the register. Expressed a different way, the value we need to produce a given frequency can be computed as:

```{math}
n = \frac{C}{32f}
```

For the F256 the system clock is 3.57 MHz, which means:

```{math}
n = \frac{111,563}{f}
```

So, let us say we want channel 1 to produce a concert A, which is 440Hz at maximum volume. The value we need to set for the frequency code is 111,320 / 440 = 253 or `$FE`. We can do that with this code:

```64tass
    lda #$90        ; %10010000 = Channel 1 attenuation = 0
    sta $D600       ; Send it to left PSG
    sta $D610       ; Send it to right PSG

    lda #$8E        ; %10001100 = Set the low 4 bits of the frequency code
    sta $D600       ; Send it to left PSG
    sta $D610       ; Send it to right PSG

    lda #$0F        ; %00001111 = Set the high 6 bits of the frequency
    sta $D600       ; Send it to left PSG
    sta $D610       ; Send it to right PSG
```

To turn it off later, we just need to write:

```64tass
    lda #$9F        ; %10011111 = Channel 1 attenuation = 15 (silence)
    sta $D600       ; Send it to left PSG
    sta $D610       ; Send it to right PSG
```

### Noise

Noise works differently from tones, since it is random. The noise generator on the PSG can produce two styles of noise determined by the FB bit: white noise (FB = `1`), and periodic (FB = `0`). The noise has a sort of frequency, based on either the system clock or the current output of tone 3. This frequency is set using the F1 and F0 bits:

```{table} SN76489 noise frequencies
:name: tab:psg_noise_freq

|  F1   |  F0   |   Frequency   |
| :---: | :---: | :-----------: |
|  `0`  |  `0`  |   *C* / 512   |
|  `0`  |  `1`  |  *C* / 1024   |
|  `1`  |  `0`  |  *C* / 2048   |
|  `1`  |  `1`  | Tone 3 output |
```

As an example, to set white noise of the highest frequency (*C* / 512 or around 6 kHz), we could use the code:

```64tass
    lda #$F0        ; %10010000 = Channel 3 attenuation = 0
    sta $D600       ; Send it to left PSG
    sta $D610       ; Send it to right PSG

    lda #$E4        ; %11100100 = white noise, f = C/512
    sta $D600       ; Send it to left PSG
    sta $D610       ; Send it to right PSG
```

To turn it off later, we just need to write:

```64tass
    lda #$FF        ; %1ff11111 = Channel 3 attenuation = 15 (silence)
    sta $D600       ; Send it to left PSG
    sta $D610       ; Send it to right PSG
```

## Using the SIDs

The SID is a full-featured analog sound synthesizer, and a full explanation of how to use it is really beyond the scope of this document. In this document, I will provide just an introduction to the chip and list the register addresses for the SID chips (see {tableref}`sid_registers`), which are expressed as offsets from a base address. Since there are two SID chips, there are two base addresses: the left channel starts at `$D400`, and the right channel starts at `$D500`. For the F256jr, the SID chips are optional. The board comes with two unpopulated sockets into which either genuine SID chips or the various FPGA replacements may be installed. For the F256k, there is no socket for SIDs, but the two SID chips are provided by the built-in FPGAs.

The SID chip provides three independent voices (so it can play three notes at once). The three voices are almost identical in their features, with voice 3 being the only one different. Each voice can produce one of four basic sound wave forms: randomized noise, square waves, saw tooth waves, and triangle waves. These waves can be generated over a range of frequencies, and for the square waves, the width of the pulse (*i.e.* duty cycle) may be adjusted.

The type of wave form produced by a voice is controlled by the NOISE, PULSE, SAW, and TRI bits. If NOISE is set to `1`, the output is random noise. If PULSE is set, a square wave is produced. If SAW is set, a saw tooth wave is produced. If TRI is set, the voice produces a triangle wave. If PULSE is set, the duty cycle of the square wave (or pulse width, if you prefer) is set by the PW bits according to the formula
PW / 40.95 (expressed as a percent).

```{table} SID V1 and V2 registers
:name: tab:sid_registers
:class: cell-spans

| Voice | Offset |  R/W  |   7   |   6   |   5   |   4   |   3   |   2   |   1   |   0   |
| :---: | :----: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
|  V1   |   0    |   W   |  F7   |  F6   |  F5   |  F4   |  F3   |  F2   |  F1   |  F0   |
|  ^^   |   1    |   W   |  F15  |  F14  |  F13  |  F12  |  F11  |  F10  |  F9   |  F8   |
|  ^^   |   2    |   W   |  PW7  |  PW6  |  PW5  |  PW4  |  PW3  |  PW2  |  PW1  |  PW0  |
|  ^^   |   3    |   W   |   X   |   >   |   >   |   >   | PW11  | PW10  |  PW9  |  PW8  |
|  ^^   |   4    |   W   | NOISE | PULSE |  SAW  |  TRI  | TEST  | RING  | SYNC  | GATE  |
|  ^^   |   5    |   W   | ATK3  | ATK2  | ATK1  | ATK0  | DLY3  | DLY2  | DLY1  | DLY0  |
|  ^^   |   6    |   W   | STN3  | STN2  | STN1  | STN0  | RLS3  | RLS2  | RLS1  | RLS0  |
|  V2   |   7    |   W   |  F7   |  F6   |  F5   |  F4   |  F3   |  F2   |  F1   |  F0   |
|  ^^   |   8    |   W   |  F15  |  F14  |  F13  |  F12  |  F11  |  F10  |  F9   |  F8   |
|  ^^   |   9    |   W   |  PW7  |  PW6  |  PW5  |  PW4  |  PW3  |  PW2  |  PW1  |  PW0  |
|  ^^   |   10   |   W   |   X   |   >   |   >   |   >   | PW11  | PW10  |  PW9  |  PW8  |
|  ^^   |   11   |   W   | NOISE | PULSE |  SAW  |  TRI  | TEST  | RING  | SYNC  | GATE  |
|  ^^   |   12   |   W   | ATK3  | ATK2  | ATK1  | ATK0  | DLY3  | DLY2  | DLY1  | DLY0  |
|  ^^   |   13   |   W   | STN3  | STN2  | STN1  | STN0  | RLS3  | RLS2  | RLS1  | RLS0  |
```

```{table} SID V3 and miscellaneous registers
:name: tab:sid_registers_v3_global
:class: cell-spans

| Voice | Offset |  R/W  |   7    |   6   |   5   |   4   |   3   |   2    |   1    |   0    |
| :---: | :----: | :---: | :----: | :---: | :---: | :---: | :---: | :----: | :----: | :----: |
|  V3   |   14   |   W   |   F7   |  F6   |  F5   |  F4   |  F3   |   F2   |   F1   |   F0   |
|  ^^   |   15   |   W   |  F15   |  F14  |  F13  |  F12  |  F11  |  F10   |   F9   |   F8   |
|  ^^   |   16   |   W   |  PW7   |  PW6  |  PW5  |  PW4  |  PW3  |  PW2   |  PW1   |  PW0   |
|  ^^   |   17   |   W   |   X    |   >   |   >   |   >   | PW11  |  PW10  |  PW9   |  PW8   |
|  ^^   |   18   |   W   | NOISE  | PULSE |  SAW  |  TRI  | TEST  |  RING  |  SYNC  |  GATE  |
|  ^^   |   19   |   W   |  ATK3  | ATK2  | ATK1  | ATK0  | DLY3  |  DLY2  |  DLY1  |  DLY0  |
|  ^^   |   20   |   W   |  STN3  | STN2  | STN1  | STN0  | RLS3  |  RLS2  |  RLS1  |  RLS0  |
|       |   21   |   W   |   X    |   >   |   >   |   >   |   >   |  FC2   |  FC1   |  FC0   |
|  ^^   |   22   |   W   |  FC10  |  FC9  |  FC8  |  FC7  |  FC6  |  FC5   |  FC4   |  FC3   |
|  ^^   |   23   |   W   |  RES3  | RES2  | RES1  | RES0  |  EXT  | FILTV3 | FILTV2 | FILTV1 |
|  ^^   |   24   |   W   | MUTEV3 | HIGH  | BAND  |  LOW  | VOL3  |  VOL2  |  VOL1  |  VOL0  |
```

The frequency of the waveform is set by the bits {bits}`F[15:0]`. This number sets the actual frequency according the the formula:

```{math}
f_{\rm out} = \frac{FC}{16777216}
```

where: *f*{sub}`out` is the output frequency, *F* is the number set in the registers, and *C* is the system clock driving the SIDs. For the F256, *C* is 1.022714 MHz, so the formula for the F256 is:

```{math}
f_{\rm out} = \frac{F}{16.405}
```

or:

```{math}
F = 16.404f_{\rm out}
```

For example: concert A, which is 440 Hz, would be: *F* = 16.405 × 440 ≈ 7218. So, to play a concert A, you would set the frequency to `7218`, or `$1C32`.

Each of the three voices has a sound "envelope" which changes the volume of the sound during the duration of the note. There are four phases to the sound envelope: attack, decay, sustain, and release (ADSR). When the note first starts playing (that is, the GATE bit for the voice is set to `1`), it starts at the attack phase when the volume starts at zero and goes up to the current maximum volume (which is controlled by VOL3-0). How fast this happens is determined by the attack rate (ATK3-0 in the registers). Once the volume reaches the maximum, the volume goes down again to the sustain volume. This phase is called decay, and the speed at which the volume drops is determined by the DCY3-0 register values. Next, the envelope enters the sustain phase, where the volume is held steady at the sustain level (STN3-0). It stays here until the note is to stop playing (GATE is set to `0`). At this point, the envelope enters the release stage, where the volume drops back to zero at the release rate (RLS3-0).

The ADSR envelope allows the SID chip to mimic the qualities of various musical instruments or shape various sound effects. For instance, a pipe organ's notes are typically either on or off, so the attack, decay, and release rates would be set to be instantaneous, and the sustain level would be set to full. A piano, on the other hand tends to have a sharp, somewhat percussive sound at the beginning with the note holding a long time on release if not dampened.

While the different voices are independent, they can be set to alter one another through two different effects: synchronization, and ring modulation. With these features, the voices can interact with each other in the following pairs:

- Voice 1 → Voice 2
- Voice 2 → Voice 3
- Voice 3 → Voice 1

### Ring modulation

If a voice's RING bit is set and the voice is set to use the triangle wave form (TRI is set), then the triangle wave will be replaced by the combination of the two voice's frequencies. So if the RING bit of voice 1 is set, the result will be the ring modulation of voice 1 and voice 3. Ring modulation tends to produce harmonics and overtones and can be used for bell like sounds.

### Synchronization

If a voice's SYNC bit is set, the frequency it produces will be synchronized to the controlling voice. So if voice 1's SYNC bit is set, its frequency will be synchronized to voice 3.

NOTE: Voice 3 can be muted by setting MUTEV3. This is useful to have the wave forms generated by voice 3 be used for ring modulation and synchronization without having voice 3's wave forms being actually audible.

### Filtering

The SID chip can apply a filter to the audio before sending it out for amplification. The filter works at an adjustable frequency and may be used as either a high-pass filter (if HIGH is set), a low-pass filter (if LOW is set), or as a band-pass filter (if BAND is set). The filter frequency is set by the bits FC0-10. The filter may be applied or not to each voice independently. Bits FILTV1, FILTV2, and FILTV3 control whether the filter is applied to voices 1, 2, and 3 respectively. Finally, a resonance effect may be tuned on the filter using the RES0-3 bits: `0` indicates no resonance, and `15` indicates maximum resonance.

## OPL3

```{note}
This section is relevant to the F256k only. It does not apply to any of the F256 revisions.
```

The F256k includes a physical OPL3 sound chip, specifically the Yamaha YMF262 sound chip. The OPL3 provides for complex, FM synthesized sound, which allows numerous oscillators to be combined in various ways to generate musical tones. An explanation of the various registers and functions provided by the OPL3 device is well outside the scope of this manual as it deserves its own book. Only how to access those ports will be covered here.

The OPL3 provides many registers or ports for setting the various parameters. These ports are arranged in an address space of 9 bits (`$000`--`$1FF`). To access these ports, the CPU must first write the address of the port desired into one of two address registers. It then must write the data to be written to that port into the data register. To maintain compatibility with older versions of the Yamaha FM synthesizer chips, these ports are accessed through two different sets of address registers. For ports `$000` through `$0FF`, the first address register is used. For ports `$100` through `$1FF`, the second address register is used. See {tableref}`opl3_registers`.

```{table} OPL3 registers
:name: tab:opl3_registers

| Address |  R/W  | Purpose                                           |
| :-----: | :---: | ------------------------------------------------- |
| `$D580` |   W   | Address pointer register for ports `$000`--`$0FF` |
| `$D581` |   W   | Data register for all ports                       |
| `$D582` |   W   | Address pointer register for ports `$100`--`$1FF` |
```
