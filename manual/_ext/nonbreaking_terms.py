"""Keep each of `nonbreaking_terms` on one line"""

import re
from typing import Any

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.builders import Builder


def wrap_terms(app: Sphinx, tree: nodes.Node) -> None:
    terms: list[str] = sorted(app.config.nonbreaking_terms, key=len, reverse=True)
    if not terms:
        return

    pattern = re.compile("|".join(map(re.escape, terms)))

    for text in list(tree.findall(nodes.Text)):
        parent = text.parent
        if parent is None or isinstance(
            parent, (nodes.FixedTextElement, nodes.literal)
        ):
            continue

        if "nowrap" in parent.get("classes", []):
            continue  # already wrapped

        parts = pattern.split(str(text))
        if len(parts) == 1:
            continue

        found_terms = pattern.findall(str(text))
        replacement: list[nodes.Node] = [nodes.Text(parts[0])]
        for term, after in zip(found_terms, parts[1:]):
            replacement += [
                nodes.inline(term, term, classes=["nowrap"]),
                nodes.Text(after),
            ]

        index = parent.index(text)
        parent[index : index + 1] = [node for node in replacement if node.astext()]


def wrap_navigation_terms(app: Sphinx, builder: Builder) -> None:
    # only the HTML builder uses the stored table of contents and titles
    if builder.format == "html":
        for tree in [*builder.env.tocs.values(), *builder.env.titles.values()]:
            wrap_terms(app, tree)


def wrap_page_terms(app: Sphinx, doctree: nodes.document, docname: str) -> None:
    wrap_terms(app, doctree)


def setup(app: Sphinx) -> dict[str, Any]:
    app.add_config_value("nonbreaking_terms", [], "html", list)
    app.connect("write-started", wrap_navigation_terms)
    app.connect("doctree-resolved", wrap_page_terms)

    return {
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
