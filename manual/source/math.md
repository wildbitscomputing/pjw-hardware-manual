# Integer math coprocessor

The F256 includes a built-in math coprocessor for integer math. This coprocessor provides fast 16-bit unsigned multiplication and division. As well as a 32-bit adder. The use of this coprocessor is straightforward: both operands are written to the appropriate registers and then the result is read for the corresponding answer register. The math units are completely separate blocks using separate registers, so they function independently of each other.

```{table} Unsigned multiplication registers
:name: tab:math_mult_reg

| Address |  R/W  |    Name    |            Data             |
| :-----: | :---: | :--------: | :-------------------------: |
| `$DE00` |  R/W  | `MULU_A_L` |     Unsigned A Low Byte     |
| `$DE01` |  R/W  | `MULU_A_H` |    Unsigned A High Byte     |
| `$DE02` |  R/W  | `MULU_B_L` |     Unsigned B Low Byte     |
| `$DE03` |  R/W  | `MULU_B_H` |    Unsigned B High Byte     |
| `$DE10` |   R   | `MULU_LL`  | *A* × *B* (unsigned) byte 0 |
| `$DE11` |   R   | `MULU_LH`  | *A* × *B* (unsigned) byte 1 |
| `$DE12` |   R   | `MULU_HL`  | *A* × *B* (unsigned) byte 2 |
| `$DE13` |   R   | `MULU_HH`  | *A* × *B* (unsigned) byte 3 |
```

```{table} Unsigned division registers
:name: tab:math_div_reg

| Address |  R/W  |     Name     |                    Data                    |
| :-----: | :---: | :----------: | :----------------------------------------: |
| `$DE04` |  R/W  | `DIVU_DEN_L` |       Unsigned Denominator Low Byte        |
| `$DE05` |  R/W  | `DIVU_DEN_H` |       Unsigned Denominator High Byte       |
| `$DE06` |  R/W  | `DIVU_NUM_L` |        Unsigned Numerator Low Byte         |
| `$DE07` |  R/W  | `DIVU_NUM_H` |        Unsigned Numerator High Byte        |
| `$DE14` |   R   |  `QUOU_LL`   | Quotient of NUM / DEN (unsigned) low byte  |
| `$DE15` |   R   |  `QUOU_LH`   | Quotient of NUM / DEN (unsigned) high byte |
| `$DE16` |   R   |  `REMU_HL`   | Remainder of NUM / DEN (unsigned) low byte |
| `$DE17` |   R   |  `REMU_HH`   | Remainder of NUM / DEN (unsigned) low byte |
```

```{table} Unsigned 32-bit addition registers
:name: tab:math_add_reg

| Address |  R/W  |    Name    |            Data             |
| :-----: | :---: | :--------: | :-------------------------: |
| `$DE08` |  R/W  | `ADD_A_LL` |      Unsigned A byte 0      |
| `$DE09` |  R/W  | `ADD_A_LH` |      Unsigned A byte 1      |
| `$DE0A` |  R/W  | `ADD_A_HL` |      Unsigned A byte 2      |
| `$DE0B` |  R/W  | `ADD_A_HH` |      Unsigned A byte 3      |
| `$DE0C` |  R/W  | `ADD_B_LL` |      Unsigned B byte 0      |
| `$DE0D` |  R/W  | `ADD_B_LH` |      Unsigned B byte 1      |
| `$DE0E` |  R/W  | `ADD_B_HL` |      Unsigned B byte 2      |
| `$DE0F` |  R/W  | `ADD_B_HH` |      Unsigned B byte 3      |
| `$DE18` |   R   | `ADD_R_LL` | *A* + *B* (unsigned) byte 0 |
| `$DE19` |   R   | `ADD_R_LH` | *A* + *B* (unsigned) byte 1 |
| `$DE1A` |   R   | `ADD_R_HL` | *A* + *B* (unsigned) byte 2 |
| `$DE1B` |   R   | `ADD_R_HH` | *A* + *B* (unsigned) byte 3 |
```
