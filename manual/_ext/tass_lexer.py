"""Lexer for syntax highlighting 64tass assembly listings"""

from pygments.lexer import inherit
from pygments.lexers.asm import Ca65Lexer
from pygments.token import Keyword, Operator, Punctuation
from sphinx.application import Sphinx


class Tass64Lexer(Ca65Lexer):
    name = "64TASS"
    aliases = ["64tass"]

    W65C02_MNEMONICS = (
        r"\b(?:bra|phx|phy|plx|ply|stp|stz|trb|tsb|wai)\b(?!:)",
        Keyword,
    )

    TASS64_TOKENS = [
        (r"`", Operator),
        (r"\?", Punctuation),
    ]

    tokens = {
        "root": [
            W65C02_MNEMONICS,
            *TASS64_TOKENS,
            inherit,
        ],
    }


def setup(app: Sphinx) -> dict[str, bool]:
    app.add_lexer("64tass", Tass64Lexer)

    return {
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
