"""Number examples throughout the manual

An example is a section with an `ex:<name>` label, e.g.

    (ex:bitmap)=
    ### Display a Bitmap

Like tables, examples are numbered per chapter, e.g. "Example 2.1"
"""

from typing import Any

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.environment import BuildEnvironment

SECTION_NAME_PREFIX = "ex:"

# Example number (chapter, example) by section ID
type ExampleNumber = dict[str, tuple[int, ...]]


def is_example(section: nodes.section) -> bool:
    return any(name.startswith(SECTION_NAME_PREFIX) for name in section["names"])


def get_example_num(env: BuildEnvironment, docname: str) -> ExampleNumber:
    chapter_num = env.toc_secnumbers.get(docname, {}).get("")
    if not chapter_num:
        return {}

    examples = filter(is_example, env.get_doctree(docname).findall(nodes.section))
    return {
        section["ids"][0]: (*chapter_num, i)
        for i, section in enumerate(examples, start=1)
    }


def number_examples(app: Sphinx, doctree: nodes.document, docname: str) -> None:
    example_sections = [s for s in doctree.findall(nodes.section) if is_example(s)]

    if app.builder.format == "latex":
        # add an empty `example` container to marks the heading for LaTeX
        for section in example_sections:
            section.insert(0, nodes.container(classes=["example"]))
    else:
        numbers = get_example_num(app.env, docname)
        for section in example_sections:
            number = ".".join(map(str, numbers[section["ids"][0]]))
            title_prefix = nodes.inline(
                rawsource="",
                text=f"Example {number}",
                classes=["example-number"],
            )

            section[0].insert(0, title_prefix)


def setup(app: Sphinx) -> dict[str, Any]:
    app.connect("doctree-resolved", number_examples)

    return {
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
