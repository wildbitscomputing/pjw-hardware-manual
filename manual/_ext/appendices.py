"""Letter-numbered appendices in HTML output

PDF output is handled entirely through LaTeX's `\\appendix`.
"""

from collections.abc import Iterator, Mapping
from string import ascii_uppercase
from typing import Any, cast

from docutils import nodes
from list_of import (
    ItemNumber,
    NumberedItems,
    set_numbered_items_by_type,
)
from sphinx import addnodes
from sphinx.application import Sphinx
from sphinx.environment import BuildEnvironment

CLASS = "appendices"
TOC_LABEL_CLASS = "appendix-label"


def appendix_docnames(env: BuildEnvironment) -> list[str]:
    """All of the appendix docs"""

    return [
        docname
        for toctree in appendix_toctrees(env)
        for _title, docname in toctree["entries"]
    ]


def appendix_toctrees(env: BuildEnvironment) -> Iterator[addnodes.toctree]:
    for docname in env.numbered_toctrees:
        for toctree in env.get_doctree(docname).findall(addnodes.toctree):
            if is_appendix_toctree(toctree):
                yield toctree


def is_appendix_toctree(toctree: addnodes.toctree) -> bool:
    # the toctree's `class` option goes on its wrapper
    wrapper = toctree.parent
    return wrapper is not None and CLASS in wrapper["classes"]


def as_letter(number: ItemNumber) -> ItemNumber:
    if not number or isinstance(number[0], str):
        return number

    return (ascii_uppercase[number[0] - 1], *number[1:])


def letter_appendices(app: Sphinx, env: BuildEnvironment) -> list[str]:
    for docname in appendix_docnames(env):
        # letter the appendices
        lettered_section_numbers = lettered(env.toc_secnumbers.get(docname, {}))
        env.toc_secnumbers[docname] = cast(
            dict[str, tuple[int, ...]], lettered_section_numbers
        )

        # renumber the figures and tables within the appendices
        numbered_items = {
            item_type: renumbered_items(items)
            for item_type, items in env.toc_fignumbers.get(docname, {}).items()
        }

        set_numbered_items_by_type(env, docname, numbered_items)

        if letter := lettered_section_numbers.get(""):
            label_toc_entry(env.tocs[docname], letter[0])

    return []


def lettered(numbers: Mapping[str, ItemNumber]) -> dict[str, ItemNumber]:
    return {anchor: as_letter(number) for anchor, number in numbers.items()}


def renumbered_items(items: Mapping[str, ItemNumber]) -> NumberedItems:
    # Sphinx shares its per-chapter item counter between toctrees, so by default
    # items in appendix N continue the count of chapter N; manually renumber them
    counts: dict[ItemNumber, int] = {}
    result: NumberedItems = {}

    for item_id, number in sorted(items.items(), key=lambda item: item[1]):
        chapter_num = number[:-1]
        counts[chapter_num] = counts.get(chapter_num, 0) + 1
        result[item_id] = (*as_letter(chapter_num), counts[chapter_num])

    return result


def label_toc_entry(toc: nodes.Node, letter: int | str) -> None:
    """Replace the "N. " of a ToC entry with "Appendix A: " """

    reference = next(toc.findall(nodes.reference))
    reference["secnumber"] = None

    label = nodes.inline("", f"Appendix {letter}: ", classes=[TOC_LABEL_CLASS])
    first = reference[0]
    if isinstance(first, nodes.inline) and TOC_LABEL_CLASS in first["classes"]:
        # update an existing "Appendix A: " label (the ToC is kept between builds)
        reference[0] = label
    else:
        reference.insert(0, label)


def setup(app: Sphinx) -> dict[str, Any]:
    app.connect(
        "env-get-updated",
        letter_appendices,
        priority=600,  # run after Sphinx numbered sections and figures
    )

    return {
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
