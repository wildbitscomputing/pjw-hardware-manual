"""Custom syntax support for multiple table header rows"""

import re
from typing import Any

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.transforms import SphinxSmartQuotes, SphinxTransform

DASHES = re.compile(r"^-+$")


class ExtraHeaderRows(SphinxTransform):
    """Markdown doesn't natively support multiple table header rows. Any extra
    separator row (`| --- | --- |`) becomes an ordinary body row with dashes as
    cell content. This transform moves every row above the last separator row in
    a table's body into the header and removes the separator rows.
    """

    # run before Sphinx turns our "header row" dashes into em dashes
    default_priority = SphinxSmartQuotes.default_priority - 1

    def apply(self, **kwargs: Any) -> None:
        for body in list(self.document.findall(nodes.tbody)):
            rows = list(body.children)
            separator_rows = [i for i, row in enumerate(rows) if is_separator_row(row)]
            if not separator_rows:
                continue

            header = next(body.parent.findall(nodes.thead))
            for i, row in enumerate(rows[: separator_rows[-1] + 1]):
                body.remove(row)
                if i not in separator_rows:
                    header.append(row)


def is_separator_row(row: nodes.row) -> bool:
    return all(DASHES.match(cell.astext()) for cell in row.children)


def setup(app: Sphinx) -> dict[str, Any]:
    app.add_transform(ExtraHeaderRows)

    return {
        "env_version": 1,  # bump whenever we change the extension's doctree output
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
