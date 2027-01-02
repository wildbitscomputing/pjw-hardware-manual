"""`list-of-tables` directive

Used on the HTML-only list of tables page; the PDF output gets its list of tables
from LaTeX's `\\listoftables`.
"""

from typing import Any

from list_of import NumberedItems, add_list_directive, numbered_items_by_type
from sphinx.application import Sphinx
from sphinx.environment import BuildEnvironment


def numbered_tables(env: BuildEnvironment, docname: str) -> NumberedItems:
    return numbered_items_by_type(env, docname).get("table", {})


def setup(app: Sphinx) -> dict[str, Any]:
    app.setup_extension("list_of")  # the list machinery
    add_list_directive(app, "list-of-tables", numbered_tables)

    return {
        "env_version": 1,  # bump whenever we change the extension's doctree output
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
