import sys
from pathlib import Path

BASE_PATH = Path(__file__).resolve().parent

sys.path.insert(0, str(BASE_PATH / "_ext"))

from brand_colors import BrandColors  # noqa: E402

project = "Foenix F256 Reference Manual"
author = "Peter Weingartner"
copyright = "Peter Weingartner, CC BY-SA 4.0"

extensions = [
    "myst_parser",
    "chapter_headings",
    "table_spans",  # merged table cells support
    "tass_lexer",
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

highlight_language = "none"  # default language
highlight_options = {"64tass": {"tabsize": 4}}
pygments_style = "listing_style.ListingStyle"

# HTML options
#
html_static_path = [  # dir contents to copy to the HTML output's  `_static/` dir
    "_static",
    "fonts",
]

html_css_files = ["colors.css", "fonts.css", "manual.css"]

html_context = {
    "brand_colors": {  # for `_static/colors.css_t`
        c.css_name: c.value for c in BrandColors
    }
}

html_theme_options = {
    "font_family": '"IBM Plex Serif", serif',
    "head_font_family": "Poppins, sans-serif",
    "code_font_family": '"IBM Plex Mono", monospace',
    "page_width": "1160px",
    "body_max_width": "none",
}

# LaTeX options
#
latex_engine = "xelatex"  # allow Unicode symbols such as × and ■
latex_documents = [
    ("index", "f256-reference-manual.tex", project, author, "manual"),
]

latex_table_style = ["standard"]


def list_files(dir: str, pattern: str) -> list[str]:
    return [
        path.relative_to(BASE_PATH).as_posix()
        for path in sorted((BASE_PATH / dir).rglob(pattern))
    ]


latex_additional_files = [
    *list_files("latex", "*.texp"),
    *list_files("fonts", "*.ttf"),
]

latex_elements = {
    "fncychap": "",  # chapter headings are styled in `headings.texp`
    "geometry": r"\usepackage[letterpaper,inner=1.5in,outer=1in,top=0.75in,bottom=0.75in,twoside]{geometry}",
    "fontpkg": r"\input{fonts.texp}",
    "preamble": "\n".join(
        [
            *(
                rf"\definecolor{{{c.latex_name}}}{{HTML}}{{{c.value[1:].upper()}}}"
                for c in BrandColors
            ),
            r"\input{headings.texp}",
            r"\input{toc.texp}",
            r"\input{listings.texp}",
            r"\input{admonitions.texp}",
            r"\input{lists.texp}",
        ]
    ),
    # ToC entries are links; keep `hyperref`s link color from overriding their color
    "tableofcontents": r"""
\begingroup
  \hypersetup{linkcolor=midnightblue}
  \sphinxtableofcontents
\endgroup
""",
    # IBM Plex Mono lacks U+2423, which Sphinx uses to mark a wrapped space in code;
    # use a math symbol instead
    "sphinxsetup": r"verbatimvisiblespace={\textcolor{red}{\ensuremath{\sqcup}}}",
}
