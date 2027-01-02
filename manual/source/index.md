{.title-page-title}
# Wildbits K2 and Jr2 [Hardware Reference Manual]{.subtitle}

::::{only} html
:::{container} short-atrribution
Based on the original F256 manual by Peter Weingartner
:::
::::

% Unnumbered entries

```{toctree}
---
maxdepth: 2
---
figures
tables
examples
```

% Chapters

```{toctree}
---
maxdepth: 2
numbered: 1
---
introduction
memory
text
graphics
sprites
tiles
vicky-misc
sound
interrupts
time
via
controllers
sdc
kbd-mouse
uart
dma
sysctrl
iec
math
debug
expansion
connectors
```

% Appendices

```{raw} latex
\appendix
```

```{toctree}
---
maxdepth: 1
numbered: 1
class: appendices
---
memory-map
charset
links
```

::::{only} html
:::{container} full-attribution
% Keep this footer in sync with the PDF counterpart in `latex/titlepage.texp`

Based on the [*Foenix F256 Reference Manual*](https://github.com/pweingar/F256Manual) by Peter Weingartner, with edits and contributions by Aleksey Gurtovoy and Matthias Brukner.

Copyright © {{ copyright_holders | join('\\\nCopyright © ') }}

This work is licensed under the Creative Commons Attribution-ShareAlike 4.0 International License. To view a copy of this license, visit <http://creativecommons.org/licenses/by-sa/4.0/> or send a letter to Creative Commons, PO Box 1866, Mountain View, CA 94042, USA.

Revision {{ '[{0}](https://github.com/wildbitscomputing/pjw-hardware-manual/tree/{0})'.format(revision) }}, built {{today}}
:::
::::
