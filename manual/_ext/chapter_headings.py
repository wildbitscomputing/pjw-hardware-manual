"""Add 'Chapter N' and 'Appendix A' chapter prefixes in HTML output

Note that PDF output is handled entierly through LaTeX.
"""

import re
from typing import Any

from list_of import is_appendix_number
from sphinx.application import Sphinx

# default HTML output for a chapter heading's number
CHAPTER_NUMBER = re.compile(r'<h1><span class="section-number">(\d+|[A-Z])\. </span>')


def amend_chapter_heading(
    app: Sphinx,
    pagename: str,
    templatename: str,
    context: dict[str, Any],
    doctree,
) -> None:
    if body := context.get("body"):
        if chapter_num := app.env.toc_secnumbers.get(pagename, {}).get(""):
            name = "Appendix" if is_appendix_number(chapter_num) else "Chapter"
            context["body"] = CHAPTER_NUMBER.sub(
                rf'<h1><span class="section-number">{name} \1</span>', body, count=1
            )


def setup(app: Sphinx) -> dict[str, bool]:
    app.connect("html-page-context", amend_chapter_heading)

    return {
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
