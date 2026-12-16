"""Keep documents marked `html_only: true` out of non-HTML output"""

from typing import Any

from docutils import nodes
from sphinx import addnodes
from sphinx.application import Sphinx


def drop_html_only_docs(app: Sphinx, doctree: nodes.document, docname: str) -> None:
    if app.builder.format == "html":
        return

    # remove html_only subdocs from the resolved doctree; `start_of_file` node marks
    # start of a new file
    for doc in list(doctree.findall(addnodes.start_of_file)):
        frontmatter = app.env.metadata[doc["docname"]]
        if str(frontmatter.get("html_only")).lower() == "true":
            doc.parent.remove(doc)


def setup(app: Sphinx) -> dict[str, Any]:
    app.connect("doctree-resolved", drop_html_only_docs)

    return {
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
