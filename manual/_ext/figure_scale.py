"""Per-output figure scaling

Adds `html-scale` and `pdf-scale` options to the `figure` directive:

    ```{figure} images/mmu_address_xlate.*
    :html-scale: 80%
    :pdf-scale: 65%
    ```
"""

from typing import Any

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.application import Sphinx
from sphinx.directives.patches import Figure

SCALE_OPTIONS = {
    "html-scale": "html",
    "pdf-scale": "latex",
}


class ScaledFigure(Figure):
    option_spec = {
        **Figure.option_spec,
        **{option: directives.percentage for option in SCALE_OPTIONS},
    }


def apply_scales(app: Sphinx, doctree: nodes.document, docname: str) -> None:
    for image in doctree.findall(nodes.image):
        for option, format in SCALE_OPTIONS.items():
            if option in image and app.builder.format == format:
                image["scale"] = image[option]


def setup(app: Sphinx) -> dict[str, Any]:
    app.add_directive("figure", ScaledFigure, override=True)
    app.connect("doctree-resolved", apply_scales)

    return {
        "env_version": 1,  # bump whenever we change the extension's doctree output
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
