"""Left-align tables by default

Sphinx has no built-in option for setting default table alignment, so we're
doing it through an extension.
"""

from typing import Any

from docutils import nodes
from sphinx.application import Sphinx

DEFAULT_ALIGNMENT = "left"


def align_tables(app: Sphinx, doctree: nodes.document) -> None:
    for table in doctree.findall(nodes.table):
        table.setdefault("align", DEFAULT_ALIGNMENT)


def setup(app: Sphinx) -> dict[str, Any]:
    app.connect("doctree-read", align_tables)

    return {
        "env_version": 1,  # bump whenever we change the extension's doctree output
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
