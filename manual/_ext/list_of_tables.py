"""`list-of-tables` directive: a list of numbered tables, one block per chapter

Used on the HTML-only list of tables page; the PDF output gets its list of tables
from LaTeX's `\\listoftables`.
"""

from collections.abc import Callable
from typing import Any

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.util.docutils import SphinxDirective
from sphinx.util.nodes import make_refnode

# Table number (chapter, table) by table ID
type TableNumbers = dict[str, tuple[int, ...]]

# Link to the table with the given ID in the given document, with the given content
type MakeTableEntry = Callable[[str, str, list[nodes.Node]], nodes.reference]


# Custom 'list-of-tables' node
class list_of_tables(nodes.General, nodes.Element):
    pass


# Custom 'list-of-tables' directive
class ListOfTables(SphinxDirective):
    def run(self) -> list[nodes.Node]:
        # make the document holding the table list dependent on every other document
        for docname in self.env.found_docs - {self.env.docname}:
            self.env.note_dependency(self.env.doc2path(docname))

        return [list_of_tables()]


def fill_lists(app: Sphinx, doctree: nodes.document, docname: str) -> None:
    def make_table_entry(
        chapter_doc: str,
        table_id: str,
        title: list[nodes.Node],
    ) -> nodes.reference:
        return make_refnode(
            builder=app.builder,
            fromdocname=docname,
            todocname=chapter_doc,
            targetid=table_id,
            child=title,
        )

    for node in doctree.findall(list_of_tables):
        per_chapter_table_lists: list[nodes.bullet_list] = []

        for chapter_doc, numbers in app.env.toc_fignumbers.items():
            if not (tables := numbers.get("table")):
                continue

            element_ids = app.env.get_doctree(chapter_doc).ids
            per_chapter_table_lists.append(
                get_chapter_tables(chapter_doc, tables, element_ids, make_table_entry)
            )

        node.replace_self(per_chapter_table_lists)


def get_chapter_tables(
    chapter_doc: str,
    tables: TableNumbers,
    element_ids: dict[str, nodes.Element],
    make_table_entry: MakeTableEntry,
) -> nodes.bullet_list:
    entries = nodes.bullet_list(classes=["list-of-tables"])

    for table_id, number in tables.items():
        caption = next(element_ids[table_id].findall(nodes.title))
        number_text = nodes.inline(
            rawsource="",
            text=".".join(map(str, number)),
            classes=["table-number"],
        )

        entry = make_table_entry(
            chapter_doc,
            table_id,
            [number_text, *(n.deepcopy() for n in caption.children)],
        )

        entries += nodes.list_item("", nodes.paragraph("", "", entry))

    return entries


def setup(app: Sphinx) -> dict[str, Any]:
    app.add_node(list_of_tables)
    app.add_directive("list-of-tables", ListOfTables)
    app.connect("doctree-resolved", fill_lists)

    return {
        "env_version": 1,  # bump whenever we change the extension's doctree output
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
