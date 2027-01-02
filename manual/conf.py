import subprocess
import sys
from datetime import date
from pathlib import Path

BASE_PATH = Path(__file__).resolve().parent

sys.path.insert(0, str(BASE_PATH / "_ext"))

from brand_colors import BrandColors  # noqa: E402

project = "Wildbits K2 and Jr2 Hardware Reference Manual"
author = "Peter Weingartner, Aleksey Gurtovoy and Matthias Brukner"

# copyright holders, rendered on the copyright page / in the attribution footer
COPYRIGHT_HOLDERS = [
    "2022–2025 Peter Weingartner",
    "2026 Wildbits Computing Company",
]

copyright = "; ".join(COPYRIGHT_HOLDERS)  # built-in HTML footer


def git_revision() -> str:
    result = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        check=False,
        cwd=BASE_PATH,
        capture_output=True,
        text=True,
    )

    return result.stdout.strip() if result.returncode == 0 else "unknown"


# the revision and the build date on the copyright page / attribution footer
REVISION = git_revision()
today = f"{date.today():%B %-d, %Y}"

extensions = [
    "myst_parser",
    "sphinxcontrib.rsvgconverter",  # render font glyphs in PDF, not used for figures
    "html_only",
    "chapter_headings",
    "appendices",
    "table_header_rows",
    "table_spans",  # merged table cells support
    "table_layout",
    "example_numbering",
    "object_refs",
    "bit_fields",
    "list_of_figures",
    "list_of_tables",
    "list_of_examples",
    "tass_lexer",
    "nonbreaking_terms",
    "figure_scale",
    "font_glyphs",
]

myst_enable_extensions = [
    "attrs_block",
    "attrs_inline",
    "colon_fence",
    "deflist",
    "dollarmath",
    "substitution",
]

myst_substitutions = {
    "revision": REVISION,
    "today": today,
    "copyright_holders": COPYRIGHT_HOLDERS,
}

# top-level Markdown only; `includes/` holds files included by other chapters
include_patterns = ["*.md"]

suppress_warnings = [
    "myst.header"  # don't warn if a header skips a level
]

numfig = True
numfig_format = {
    "table": "Table\u00a0%s",
    "figure": "Figure\u00a0%s",
    "example": "Example\u00a0%s",
    "section": "Chapter\u00a0{number}, {name}",
    "appendix": "Appendix\u00a0{number}, {name}",
}

highlight_language = "none"  # default language
highlight_options = {"64tass": {"tabsize": 4}}
pygments_style = "listing_style.ListingStyle"

# Chapters converted to the ruled table layout
ruled_table_chapters = []

# Our own `tabulary` and `tabular` table templates; see `_templates/latex/`
templates_path = ["_templates/latex"]

# HTML options
#
html_static_path = [  # dir contents to copy to the HTML output's  `_static/` dir
    "_static",
    "fonts",
]

html_css_files = ["colors.css", "fonts.css", "manual.css"]

# Don't wrap or hyphenate these
nonbreaking_terms = ["I/O"]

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
    "sidebar_width": "240px",
    "body_max_width": "none",
}

# LaTeX options
#
latex_engine = "xelatex"  # allow Unicode symbols such as × and ■
latex_documents = [
    ("index", "f256-reference-manual.tex", project, author, "manual"),
]

latex_table_style = ["standard", "colorrows"]


def list_files(dir: str, pattern: str) -> list[Path]:
    return sorted(p.relative_to(BASE_PATH) for p in (BASE_PATH / dir).rglob(pattern))


latex_partials = list_files("latex", "*.texp")

latex_additional_files = [
    p.as_posix() for p in [*latex_partials, *list_files("fonts", "*.ttf")]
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
            rf"\newcommand{{\manualrevision}}{{{REVISION}}}",
            rf"\newcommand{{\manualcopyrightholders}}{{{','.join(COPYRIGHT_HOLDERS)}}}",
            *(rf"\input{{{p.name}}}" for p in latex_partials),
        ]
    ),
    # Custom ToC followed by the lists of figures, tables and examples
    "tableofcontents": r"""
\begingroup
  \parskip 0pt
  \tableofcontents
  \cleardoublepage
  \phantomsection
  \addcontentsline{toc}{chapter}{\listfigurename}
  \listoffigures
  \cleardoublepage
  \phantomsection
  \addcontentsline{toc}{chapter}{\listtablename}
  \listoftables
  \cleardoublepage
  \phantomsection
  \addcontentsline{toc}{chapter}{\listexamplename}
  \listofexample
\endgroup
\cleardoublepage
""",
    # IBM Plex Mono lacks U+2423, which Sphinx uses to mark a wrapped space in code;
    # use a math symbol instead
    "sphinxsetup": r"verbatimvisiblespace={\textcolor{red}{\ensuremath{\sqcup}}}",
}
