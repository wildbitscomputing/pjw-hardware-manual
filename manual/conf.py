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

# HTML options
#
html_static_path = [
    "_static",
    "fonts",
]  # dir contents to copy to the HTML output's  `_static/` dir

html_css_files = ["fonts.css", "manual.css"]
html_theme_options = {
    "font_family": '"IBM Plex Serif", serif',
    "head_font_family": "Poppins, sans-serif",
    "code_font_family": '"IBM Plex Mono", monospace',
}

# LaTeX options
#
latex_engine = "xelatex"  # allow Unicode symbols such as × and ■
latex_documents = [
    ("index", "f256-reference-manual.tex", project, author, "manual"),
]

latex_table_style = ["standard"]

latex_additional_files = [
    "latex/fonts.texp",
    *(
        path.relative_to(BASE_PATH).as_posix()
        for path in sorted((BASE_PATH / "fonts").rglob("*.ttf"))
    ),
]

latex_elements = {
    "fontpkg": r"\input{fonts.texp}",
    # IBM Plex Mono lacks U+2423, which Sphinx uses to mark a wrapped space in code;
    # use a math symbol instead
    "sphinxsetup": r"verbatimvisiblespace={\textcolor{red}{\ensuremath{\sqcup}}}",
}
