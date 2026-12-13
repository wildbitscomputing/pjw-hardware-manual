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

BRAND_COLORS = {
    "midnight-blue": "#1d2c78",
    "river-blue": "#6ba7bb",
    "fern-green": "#44a348",
    "mango": "#fdbb3a",
    "burnt-orange": "#f1632b",
    "dragon-fire": "#ee4025",
}


# HTML options
#
html_static_path = [
    "_static",
    "fonts",
]  # dir contents to copy to the HTML output's  `_static/` dir

html_css_files = ["colors.css", "fonts.css", "manual.css"]
html_context = {"brand_colors": BRAND_COLORS}  # for `_static/colors.css_t`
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
    "geometry": r"\usepackage[letterpaper,inner=1.5in,outer=1in,top=0.75in,bottom=0.75in,twoside]{geometry}",
    "fontpkg": r"\input{fonts.texp}",
    "preamble": "\n".join(
        [
            *(
                rf"\definecolor{{{name.replace('-', '')}}}{{HTML}}{{{value[1:].upper()}}}"
                for name, value in BRAND_COLORS.items()
            ),
            r"\input{headings.texp}",
            r"\input{toc.texp}",
            r"\input{listings.texp}",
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
