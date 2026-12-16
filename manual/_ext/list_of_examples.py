"""`list-of-examples` directive

Produces a list of all examples, grouped by chapter. Used in HTML-only
`examples.md`; the PDF output gets its list of examples from LaTeX.
"""

from typing import Any

from example_numbering import get_example_num
from list_of import add_list_directive
from sphinx.application import Sphinx


def setup(app: Sphinx) -> dict[str, Any]:
    app.setup_extension("list_of")  # the list machinery
    add_list_directive(app, "list-of-examples", get_example_num)

    return {
        "env_version": 1,  # bump whenever we change the extension's doctree output
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
