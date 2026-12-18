"""Custom `{bits}` role for referencing bit ranges and individual bits of a field

Example syntax: {bits}`ADDR[15:8]` or {bits}`SSX[0]`.

Renders the field name followed by the bit range as a subscript.
"""

import re
from typing import Any

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.util.docutils import SphinxRole

BIT_FIELD = re.compile(r"(?P<name>\w+)(?P<bits>\[(?P<high>\d+)(?::(?P<low>\d+))?\])")


class BitsRole(SphinxRole):
    def run(self) -> tuple[list[nodes.Node], list[nodes.system_message]]:
        def invalid_role(*, text: str, rawtext: str, msg: str):
            message = self.inliner.reporter.error(
                f"invalid bit field {text!r}: {msg}",
                line=self.lineno,
            )

            problem = self.inliner.problematic(rawtext, rawtext, message)
            return [problem], [message]

        field = BIT_FIELD.fullmatch(self.text)
        if not field:
            return invalid_role(
                text=self.text,
                rawtext=self.rawtext,
                msg="unrecognized bit range format, expected e.g. {bits}`ADDR[15:8]` or {bits}`SSX[0]`",
            )

        if field["low"] and int(field["high"]) <= int(field["low"]):
            return invalid_role(
                text=self.text,
                rawtext=self.rawtext,
                msg="the high bit should come first",
            )

        bit_field = nodes.inline(
            self.rawtext,
            "",
            nodes.Text(field["name"]),
            nodes.subscript("", field["bits"]),
            classes=["bit-field"],
        )

        return [bit_field], []


def setup(app: Sphinx) -> dict[str, Any]:
    app.add_role("bits", BitsRole())

    return {
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
