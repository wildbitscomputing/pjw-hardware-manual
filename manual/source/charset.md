# Character set

When the machine starts, font set 0 for the I/O-mapped text holds the glyphs in {figref}`charset`. Font set 1 starts out blank. To find a character's code, combine the hex digit of its row with the hex digit of its column. For example, character {glyph}`A` in row 4, column 1 has the code `$41`.

```{figure} images/charset.*
:name: fig:charset
:html-scale: 90%
:pdf-scale: 50%

The default text font, Petticoats
```

The letters, digits and punctuation in the default font have the same codes as in [ASCII](https://en.wikipedia.org/wiki/ASCII) (`$20`--`$7E`). The caret (`$5E`) appears as an up arrow ({glyph}`$5E`), as it did in early ASCII and on Commodore computers. Codes `$00`--`$1F` and `$7F`--`$FF` hold Wildbits symbols and graphics.

You can redefine any of the glyphs in the default font, or switch to a completely different font --- see {secref}`text_font` in {chapref}`text`.
