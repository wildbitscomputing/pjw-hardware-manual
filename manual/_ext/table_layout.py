"""Table layout and styling

Implements two table styles:

- Ruled tables are the default style for tables in chapters listed in
  `ruled_table_chapters`

- Register bit tables are marked with the `register-bits` class and are used
  for bit-by-bit register breakdowns.
"""

from typing import Any

import table_spans
from docutils import nodes
from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

PRIORITY = table_spans.PRIORITY + 100  # run after `table_spans`
TOP_BITS = ("7", "15")
UNUSED = ("\N{EM DASH}", "---")


def mark_tables(app: Sphinx, doctree: nodes.document) -> None:
    ruled = app.env.docname in app.config.ruled_table_chapters
    for table in list(doctree.findall(nodes.table)):
        if ruled:
            table["classes"].append("ruled")

        if "register-bits" in table["classes"]:
            mark_bit_table(table)


def mark_bit_table(table: nodes.table) -> None:
    if (bits := bit_columns(table)) is None:
        logger.warning(
            "no bit columns (7 or 15 down to 0) in a register-bits table",
            location=table,
        )
        return

    for row in table.findall(nodes.row):
        column = 0
        for cell in row.children:
            if column in bits:
                mark_bit_cell(cell)
            column += 1 + cell.get("morecols", 0)

    wrap_field_definitions(table)


def bit_columns(table: nodes.table) -> range | None:
    header = next(table.findall(nodes.thead), None)
    if header is None:
        return None

    header_row = next(header.findall(nodes.row))
    labels = [cell.astext() for cell in header_row.children]
    for start, label in enumerate(labels):
        if label.isdigit():
            if label not in TOP_BITS:
                return None

            expected = [str(bit) for bit in range(int(label), -1, -1)]
            if labels[start : start + len(expected)] != expected:
                return None

            return range(start, start + len(expected))

    return None


def mark_bit_cell(cell: nodes.entry) -> None:
    unused = cell.get("morecols", 0) and cell.astext() in UNUSED
    role = "unused-bits" if unused else "bit-cell"
    cell["classes"].append(role)
    for paragraph in cell.findall(nodes.paragraph):
        paragraph[:] = [nodes.inline("", "", *paragraph.children, classes=[role])]


def wrap_field_definitions(table: nodes.table) -> None:
    parent = table.parent
    following = table.next_node(descend=False, siblings=True)
    if parent is not None and isinstance(following, nodes.definition_list):
        container = nodes.container("", following, classes=["field-definitions"])
        parent.replace(following, container)


def setup(app: Sphinx) -> dict[str, Any]:
    app.add_config_value("ruled_table_chapters", [], "env", list)
    app.connect("doctree-read", mark_tables, priority=PRIORITY)

    return {
        "env_version": 1,  # bump whenever we change the extension's doctree output
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
