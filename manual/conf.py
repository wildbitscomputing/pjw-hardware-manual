import sys
from pathlib import Path

BASE_PATH = Path(__file__).resolve().parent

sys.path.insert(0, str(BASE_PATH / "_ext"))

project = "Foenix F256 Reference Manual"
author = "Peter Weingartner"
copyright = "Peter Weingartner, CC BY-SA 4.0"

extensions = [
    "myst_parser",
    "table_spans",  # merged table cells support
]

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
numfig_format = {"figure": "Figure %s"}
highlight_language = "none"

latex_engine = "xelatex"  # allow Unicode symbols such as × and ■
latex_documents = [
    ("index", "f256-reference-manual.tex", project, author, "manual"),
]

latex_table_style = ["standard"]
