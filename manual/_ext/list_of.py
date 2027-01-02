"""Lists of numbered items, such as tables, that we want to enumerate on
the corresponding index pages

Extensions such as `list_of_tables` add a `list-of-...` directive for their items
with `add_list_directive`. The lists are for the HTML-only index pages; the PDF
output gets its lists from LaTeX.
"""

from collections.abc import Callable
from typing import Any, cast

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.environment import BuildEnvironment
from sphinx.util.docutils import SphinxDirective
from sphinx.util.nodes import make_refnode

# Item number, e.g. (chapter, table); starts with a letter for items in an appendix
type ItemNumber = tuple[int | str, ...]

# Numbered items by item ID
type NumberedItems = dict[str, ItemNumber]

# Link to the item with the given ID in the given document, with the given content
type MakeItemEntry = Callable[[str, str, list[nodes.Node]], nodes.reference]

# Numbered items of a chapter document
type GetNumberedItems = Callable[[BuildEnvironment, str], NumberedItems]

# Numbered items getter for each registered `list-of-...` directive
ITEMS_BY_DIRECTIVE: dict[str, GetNumberedItems] = {}


def is_appendix_number(item_num: ItemNumber) -> bool:
    return str(item_num[0]).isalpha()


def numbered_items_by_type(
    env: BuildEnvironment,
    docname: str,
) -> dict[str, NumberedItems]:
    res = env.toc_fignumbers.get(docname, {})
    return cast(dict[str, NumberedItems], res)


def set_numbered_items_by_type(
    env: BuildEnvironment,
    docname: str,
    items: dict[str, NumberedItems],
) -> None:
    env.toc_fignumbers[docname] = cast(dict[str, dict[str, tuple[int, ...]]], items)


# A list to fill in once all documents are read
class items_list(nodes.General, nodes.Element):
    pass


class ItemsList(SphinxDirective):
    def run(self) -> list[nodes.Node]:
        # make the document holding the list dependent on every other document
        for docname in self.env.found_docs - {self.env.docname}:
            self.env.note_dependency(self.env.doc2path(docname))

        return [items_list(directive=self.name)]


def fill_lists(app: Sphinx, doctree: nodes.document, docname: str) -> None:
    def make_item_entry(
        chapter_doc: str,
        item_id: str,
        title: list[nodes.Node],
    ) -> nodes.reference:
        return make_refnode(
            builder=app.builder,
            fromdocname=docname,
            todocname=chapter_doc,
            targetid=item_id,
            child=title,
        )

    for node in doctree.findall(items_list):
        get_numbered_items = ITEMS_BY_DIRECTIVE[node["directive"]]
        per_chapter_lists: list[nodes.bullet_list] = []

        # `toc_secnumbers` has the chapter documents in ToC order
        for chapter_doc in app.env.toc_secnumbers:
            if not (numbered_items := get_numbered_items(app.env, chapter_doc)):
                continue

            element_ids = app.env.get_doctree(chapter_doc).ids
            per_chapter_lists.append(
                get_chapter_item_list(
                    chapter_doc,
                    numbered_items,
                    element_ids,
                    make_item_entry,
                )
            )

        node.replace_self(per_chapter_lists)


def get_chapter_item_list(
    chapter_doc: str,
    numbered_items: NumberedItems,
    element_ids: dict[str, nodes.Element],
    make_item_entry: MakeItemEntry,
) -> nodes.bullet_list:
    entries = nodes.bullet_list(classes=["toc-items-list"])

    for item_id, number in numbered_items.items():
        title = next(element_ids[item_id].findall(is_item_title))

        number_text = nodes.inline(
            rawsource="",
            text=".".join(map(str, number)),
            classes=["item-number"],
        )

        entry = make_item_entry(
            chapter_doc,
            item_id,
            [number_text, *(n.deepcopy() for n in title.children)],
        )

        entries += nodes.list_item("", nodes.paragraph("", "", entry))

    return entries


def is_item_title(node: nodes.Node) -> bool:
    # a table's caption and an example section's title are `nodes.title`;
    # a figure's caption is `nodes.caption`
    return isinstance(node, (nodes.title, nodes.caption))


def add_list_directive(
    app: Sphinx,
    name: str,
    get_numbered_items: GetNumberedItems,
) -> None:
    ITEMS_BY_DIRECTIVE[name] = get_numbered_items
    app.add_directive(name, ItemsList)


def setup(app: Sphinx) -> dict[str, Any]:
    app.add_node(items_list)
    app.connect("doctree-resolved", fill_lists)

    return {
        "env_version": 1,  # bump whenever we change the extension's doctree output
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
