# Code literals

Mark as code the following:

- Hex and binary literals, wherever they appear: `0xD000`, `0x45`, `0001101`

- Values read from or written to hardware or memory: set (`1`), clear (`0`),
  color `4`, an intensity from `0` to `255`

- Register names: `MMU_MEM_CTRL`, `SPI_DATA`

- Expressions that compute a value: `0xD800 + 4 * 4`

- Code in prose, including instructions, labels, symbols, etc: `lda`, `.byte`,
  `send_byte`, `$`

Leave as plain text:

- Bit-field names: GAMMA, EDIT_EN

- Numbers that identify or count things: bit positions ("bit 7"), bank, page,
  channel, layer, sprite, tile and LUT numbers, table offsets and index
  columns

- Quantities: sizes, resolutions, frequencies, coordinates, widths, strides,
  line numbers

Mark the two ends of a range separately, so that `--` still becomes a dash:
`` `0xC000`--`0xDFFF` ``, not `` `0xC000--0xDFFF` ``.
