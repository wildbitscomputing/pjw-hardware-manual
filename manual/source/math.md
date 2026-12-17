(sec:int_math_copro)=
# Integer Math Coprocessor

The F256 includes a built-in math coprocessor for integer math. This coprocessor provides fast 16-bit unsigned multiplication and division. As well as a 32-bit adder. The use of this coprocessor is straightforward: both operands are written to the appropriate registers and then the result is read for the corresponding answer register. The math units are completely separate blocks using separate registers, so they function independently of each other.

```{table} Unsigned Multiplication Registers
:name: tab:math_mult_reg

| Address | R/W | Name | Data |
| :---: | :---: | :---: | :---: |
| `0xDE00` | R/W | `MULU_A_L` | Unsigned A Low Byte |
| `0xDE01` | R/W | `MULU_A_H` | Unsigned A High Byte |
| `0xDE02` | R/W | `MULU_B_L` | Unsigned B Low Byte |
| `0xDE03` | R/W | `MULU_B_H` | Unsigned B High Byte |
| `0xDE10` | R | `MULU_LL` | *A* × *B* (unsigned) byte 0 |
| `0xDE11` | R | `MULU_LH` | *A* × *B* (unsigned) byte 1 |
| `0xDE12` | R | `MULU_HL` | *A* × *B* (unsigned) byte 2 |
| `0xDE13` | R | `MULU_HH` | *A* × *B* (unsigned) byte 3 |
```

```{table} Unsigned Division Registers
:name: tab:math_div_reg

| Address | R/W | Name | Data |
| :---: | :---: | :---: | :---: |
| `0xDE04` | R/W | `DIVU_DEN_L` | Unsigned Denominator Low Byte |
| `0xDE05` | R/W | `DIVU_DEN_H` | Unsigned Denominator High Byte |
| `0xDE06` | R/W | `DIVU_NUM_L` | Unsigned Numerator Low Byte |
| `0xDE07` | R/W | `DIVU_NUM_H` | Unsigned Numerator High Byte |
| `0xDE14` | R | `QUOU_LL` | Quotient of NUM / DEN (unsigned) low byte |
| `0xDE15` | R | `QUOU_LH` | Quotient of NUM / DEN (unsigned) high byte |
| `0xDE16` | R | `REMU_HL` | Remainder of NUM / DEN (unsigned) low byte |
| `0xDE17` | R | `REMU_HH` | Remainder of NUM / DEN (unsigned) low byte |
```

```{table} Unsigned 32-bit Addition Registers
:name: tab:math_add_reg

| Address | R/W | Name | Data |
| :---: | :---: | :---: | :---: |
| `0xDE08` | R/W | `ADD_A_LL` | Unsigned A byte 0 |
| `0xDE09` | R/W | `ADD_A_LH` | Unsigned A byte 1 |
| `0xDE0A` | R/W | `ADD_A_HL` | Unsigned A byte 2 |
| `0xDE0B` | R/W | `ADD_A_HH` | Unsigned A byte 3 |
| `0xDE0C` | R/W | `ADD_B_LL` | Unsigned B byte 0 |
| `0xDE0D` | R/W | `ADD_B_LH` | Unsigned B byte 1 |
| `0xDE0E` | R/W | `ADD_B_HL` | Unsigned B byte 2 |
| `0xDE0F` | R/W | `ADD_B_HH` | Unsigned B byte 3 |
| `0xDE18` | R | `ADD_R_LL` | *A* + *B* (unsigned) byte 0 |
| `0xDE19` | R | `ADD_R_LH` | *A* + *B* (unsigned) byte 1 |
| `0xDE1A` | R | `ADD_R_HL` | *A* + *B* (unsigned) byte 2 |
| `0xDE1B` | R | `ADD_R_HH` | *A* + *B* (unsigned) byte 3 |
```
