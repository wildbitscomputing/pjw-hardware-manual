project = "Foenix F256 Reference Manual"
author = "Peter Weingartner"
copyright = "Peter Weingartner, CC BY-SA 4.0"

extensions = ["myst_parser"]

myst_enable_extensions = ["deflist", "dollarmath"]
include_patterns = ["*.md"]  # top-level Markdown only
exclude_patterns = [
    # included by other chapters
    "bitmap.md",
    "io-page-0-tab.md",
]

suppress_warnings = [
    "myst.header"  # don't warn if a header skips a level
]

numfig = True
highlight_language = "none"

latex_engine = "xelatex"  # allow Unicode symbols such as × and ■
latex_documents = [
    ("index", "f256-reference-manual.tex", project, author, "manual"),
]
