#!/usr/bin/env -S uv run
from pathlib import Path
from typing import Annotated

import typer
from typer import Argument, BadParameter, Option

BASE_PATH = Path(__file__).resolve().parents[1]

GLYPH_WIDTH = 8
GLYPH_HEIGHT = 8

FONT_SET_SIZE = 256 * GLYPH_HEIGHT
INK, PAPER, GRID = "#000000", "#ffffff", "#e1edf1"
TRANSPARENT = None


def read_font(path: Path) -> bytes:
    return path.read_bytes()


def read_font_set(path: Path, font_set: int) -> bytes:
    data = read_font(path)
    font = data[font_set * FONT_SET_SIZE : (font_set + 1) * FONT_SET_SIZE]
    if len(font) < FONT_SET_SIZE:
        raise RuntimeError(f"{path}: no font set {font_set}")

    return font


Rect = tuple[int, int, int, int, str]  # x, y, width, height, color


def glyph_rects(font: bytes, *, code: int, x: int, y: int, scale: int) -> list[Rect]:
    """Cover the glyph's set pixels with one rectangle per horizontal run"""

    rects = []
    for row in range(GLYPH_HEIGHT):
        bits = font[code * GLYPH_HEIGHT + row]
        column = 0
        while column < GLYPH_WIDTH:
            if not bits & (0x80 >> column):
                column += 1
                continue
            start = column
            while column < GLYPH_WIDTH and bits & (0x80 >> column):
                column += 1
            rects.append(
                (
                    x + start * scale,
                    y + row * scale,
                    (column - start) * scale,
                    scale,
                    INK,
                )
            )
    return rects


def charset_chart(font: bytes, scale: int) -> tuple[int, list[Rect]]:
    """Returns the chart's size and its rectangles"""

    cell = (GLYPH_WIDTH + 4) * scale  # add two font pixels of space around each glyph

    label_scale = max(1, scale // 2)
    label_offset = (cell - GLYPH_WIDTH * label_scale) // 2
    glyph_offset = (cell - GLYPH_WIDTH * scale) // 2

    size = cell + 16 * cell + 1  # label + 16 cells + closing grid line
    rects = []

    # grid lines
    for i in range(16 + 1):
        edge = cell + i * cell
        rects.append((cell, edge, size - cell, 1, GRID))
        rects.append((edge, cell, 1, size - cell, GRID))

    # labels
    for i in range(16):
        digit = ord(f"{i:X}")
        start = cell + i * cell + label_offset
        rects += glyph_rects(
            font, code=digit, x=start, y=label_offset, scale=label_scale
        )

        rects += glyph_rects(
            font, code=digit, x=label_offset, y=start, scale=label_scale
        )

    # glyphs
    for code in range(256):
        row, column = divmod(code, 16)
        x = cell + column * cell + glyph_offset
        y = cell + row * cell + glyph_offset
        rects += glyph_rects(font, code=code, x=x, y=y, scale=scale)

    return size, rects


def write_svg(path: Path, size: int, rects: list[Rect], background: str | None) -> None:
    """Write a square image with one path for each color"""
    paths = {}
    for x, y, width, height, color in rects:
        paths.setdefault(color, []).append(f"M{x} {y}h{width}v{height}h-{width}z")

    elements = [
        f'<path fill="{color}" d="{"".join(d)}"/>' for color, d in paths.items()
    ]

    if background is not None:
        elements.insert(
            0, f'<rect width="{size}" height="{size}" fill="{background}"/>'
        )

    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}"'
        f' viewBox="0 0 {size} {size}" shape-rendering="crispEdges">\n'
        + "\n".join(elements)
        + "\n</svg>\n"
    )


def main(
    font: Annotated[
        Path,
        Argument(help="Font file (raw binary)", exists=True, dir_okay=False),
    ],
    chart: Annotated[Path | None, Option(help="Output charset SVG")] = None,
    glyphs: Annotated[
        Path | None,
        Option(help="Output glyphs dir", file_okay=False),
    ] = None,
    font_set: Annotated[int, Option("--set", help="Font set", ge=0)] = 0,
    scale: Annotated[int, Option(help="Pixel scale", ge=1)] = 4,
) -> None:
    """Renders a charset chart and individual glyph SVGs for a given 8x8 font"""

    if not chart and not glyphs:
        raise BadParameter("give `--chart`, `--glyphs` or both")

    font_data = read_font_set(font, font_set)

    if chart:
        size, rects = charset_chart(font_data, scale)
        write_svg(chart, size, rects, PAPER)

    if glyphs:
        glyphs.mkdir(parents=True, exist_ok=True)
        size = GLYPH_WIDTH * scale
        for code in range(256):
            rects = glyph_rects(font_data, code=code, x=0, y=0, scale=scale)
            write_svg(glyphs / f"glyph-{code:02X}.svg", size, rects, TRANSPARENT)


if __name__ == "__main__":
    typer.run(main)
