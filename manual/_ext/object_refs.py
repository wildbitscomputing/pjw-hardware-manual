"""Dedicated reference roles for chapters, tables, figures, sections and examples"""

from dataclasses import dataclass
from typing import Any

from docutils import nodes
from example_numbering import get_example_num
from list_of import ItemNumber, is_appendix_number
from sphinx.application import Sphinx
from sphinx.environment import BuildEnvironment
from sphinx.roles import XRefRole
from sphinx.util.nodes import make_refnode


@dataclass
class RoleDef:
    role: str
    name_prefix: str
    ref_type: str = "numref"


CHAPTER_REF = RoleDef(
    role="chapref",
    name_prefix="chapter",
    # custom reference type so we can cleanly highlight chapter titles in
    # both outputs; resolved through `resolve_chapter_ref` below
    ref_type="chapref",
)

CHAPTER_REF_TITLE_CLASS = "chapter-ref-title"

TABLE_REF = RoleDef(role="tableref", name_prefix="tab")
FIGURE_REF = RoleDef(role="figref", name_prefix="fig")
SECTION_REF = RoleDef(role="secref", name_prefix="sec", ref_type="ref")

EXAMPLE_REF = RoleDef(
    role="exref",
    name_prefix="ex",
    # examples are numbered by `example_numbering`, so `numref` can't resolve
    # them; give them a custom reference type and resolve through
    # `resolve_example_ref` below
    ref_type="exref",
)

OBJECT_REFS = [CHAPTER_REF, TABLE_REF, FIGURE_REF, SECTION_REF, EXAMPLE_REF]

REF_DOMAIN = "std"  # use the standard domain for general purpose references


class ObjectRefRole(XRefRole):
    """Custom cross-referencing role. Auto-prefixes the target with the given prefix."""

    def __init__(self, *, name_prefix: str, ref_type: str) -> None:
        # the same options as Sphinx's `numref` and `ref` roles
        super().__init__(
            lowercase=True,
            innernodeclass=nodes.inline,
            warn_dangling=True,
        )

        self.name_prefix = name_prefix
        self.ref_type = ref_type

    def run(self) -> tuple[list[nodes.Node], list[nodes.system_message]]:
        # `super` takes the reference's domain and type from the role name
        self.name = f"{REF_DOMAIN}:{self.ref_type}"
        return super().run()

    def process_link(
        self,
        env: BuildEnvironment,
        refnode: nodes.Element,
        has_explicit_title: bool,
        title: str,
        target: str,
    ) -> tuple[str, str]:
        return title, f"{self.name_prefix}:{target}"


def resolve_chapter_ref(
    app: Sphinx,
    env: BuildEnvironment,
    node: nodes.Element,
    contnode: nodes.Element,
) -> nodes.reference | None:
    """Resolve `{chapref}` to e.g. "Chapter 11, Versatile Interface Adapter" """

    if (node["refdomain"], node["reftype"]) != (REF_DOMAIN, CHAPTER_REF.ref_type):
        return None

    docname = node["reftarget"].removeprefix(f"{CHAPTER_REF.name_prefix}:")
    if not (number := env.toc_secnumbers.get(docname, {}).get("")):
        return None  # not a chapter

    if node.get("refexplicit"):
        content = contnode
    else:
        content = make_chapter_ref(
            app, number, env.titles[docname], contnode["classes"]
        )

    return make_refnode(
        app.builder,
        fromdocname=node["refdoc"],
        todocname=docname,
        targetid=None,
        child=content,
    )


def resolve_example_ref(
    app: Sphinx,
    env: BuildEnvironment,
    node: nodes.Element,
    contnode: nodes.Element,
) -> nodes.reference | None:
    """Resolve `{exref}` to e.g. "Example 4.3" """

    if (node["refdomain"], node["reftype"]) != (REF_DOMAIN, EXAMPLE_REF.ref_type):
        return None

    target = env.domains.standard_domain.labels.get(node["reftarget"])
    if not target:
        return None

    docname, section_id, _ = target
    if not (number := get_example_num(env, docname).get(section_id)):
        return None  # not an example

    if node.get("refexplicit"):
        content = contnode
    else:
        number_text = ".".join(map(str, number))
        content = nodes.inline(
            "",
            app.config.numfig_format["example"] % number_text,
            classes=contnode["classes"],
        )

    return make_refnode(
        app.builder,
        fromdocname=node["refdoc"],
        todocname=docname,
        targetid=section_id,
        child=content,
    )


def make_chapter_ref(
    app: Sphinx,
    chapter_num: ItemNumber,
    title: nodes.title,
    classes: list[str],
) -> nodes.inline:
    number_text = ".".join(map(str, chapter_num))

    format_name = "appendix" if is_appendix_number(chapter_num) else "section"
    before, after = app.config.numfig_format[format_name].split("{name}")
    chapter_title = nodes.inline(
        "",
        "",
        *(child.deepcopy() for child in title.children),
        classes=[CHAPTER_REF_TITLE_CLASS],
    )

    return nodes.inline(
        "",
        "",
        nodes.Text(before.format(number=number_text)),
        chapter_title,
        nodes.Text(after.format(number=number_text)),
        classes=classes,
    )


def setup(app: Sphinx) -> dict[str, Any]:
    for ref in OBJECT_REFS:
        app.add_role(
            ref.role,
            ObjectRefRole(name_prefix=ref.name_prefix, ref_type=ref.ref_type),
        )

    app.connect("missing-reference", resolve_chapter_ref)
    app.connect("missing-reference", resolve_example_ref)

    return {
        "env_version": 1,  # bump whenever we change the extension's doctree output
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
