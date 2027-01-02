"""Custom syntax support for merging table cells

A cell containing only `>` extends the cell to its left, and a cell containing
just `^^` extends the cell above it. Only tables marked with the `cell-spans`
class are transformed.
"""

from dataclasses import dataclass
from typing import Any, Literal

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

PRIORITY = 500  # default priority

type SpanAttr = Literal["morecols", "morerows"]


@dataclass(frozen=True)
class SpanDef:
    # allow a cell to span either several columns or several rows, but not both
    increment: SpanAttr  # attribute to increment on the span's anchor
    prohibit: SpanAttr  # attribute to prohibit on the span's anchor


COL_SPAN = SpanDef(increment="morecols", prohibit="morerows")
ROW_SPAN = SpanDef(increment="morerows", prohibit="morecols")

type Marker = Literal[">", "^^"]

SPAN_MARKERS: dict[Marker, SpanDef] = {
    ">": COL_SPAN,
    "^^": ROW_SPAN,
}


def merge_table_spans(app: Sphinx, doctree: nodes.document) -> None:
    for table in doctree.findall(nodes.table):
        if "cell-spans" in table["classes"]:
            merge_spans(table)


def merge_spans(table: nodes.table) -> None:
    def is_group(node: nodes.Node) -> bool:
        return isinstance(node, (nodes.thead, nodes.tbody))

    # handle the header's and body's rows separately, so a body row
    # can't merge into the header
    for group in list(table.findall(is_group)):
        previous: list[nodes.entry] = []
        for row in group.children:
            previous = merge_row_spans(row, previous)


def merge_row_spans(row: nodes.row, previous: list[nodes.entry]) -> list[nodes.entry]:
    grid: list[nodes.entry] = []
    for column, cell in enumerate(list(row.children)):
        if (marker := span_marker(cell)) and (
            anchor := extend_span(cell, marker, column, grid, previous)
        ):
            row.remove(cell)
            cell = anchor

        grid.append(cell)

    return grid


def span_marker(cell: nodes.entry) -> Marker | None:
    match cell.children:
        case [
            nodes.paragraph(children=[nodes.Text() as text_node])
        ]:  # a cell with a single plain text node
            if (marker := str(text_node)) in SPAN_MARKERS:
                return marker

    return None


def extend_span(
    cell: nodes.entry,
    marker: Marker,
    column: int,
    grid: list[nodes.entry],
    previous: list[nodes.entry],
) -> nodes.entry | None:
    attrs = SPAN_MARKERS[marker]

    if attrs is COL_SPAN:
        anchor_cell = grid[column - 1] if column else None
    else:
        anchor_cell = previous[column] if previous else None

    if anchor_cell is None or anchor_cell.get(attrs.prohibit, 0):
        logger.warning("invalid table span %r", marker, location=cell)
        return None

    anchor_cell[attrs.increment] = anchor_cell.get(attrs.increment, 0) + 1
    return anchor_cell


def setup(app: Sphinx) -> dict[str, Any]:
    app.connect("doctree-read", merge_table_spans, priority=PRIORITY)

    return {
        "env_version": 1,  # bump whenever we change the extension's doctree output
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
