"""Listings styling"""

from brand_colors import BrandColors
from pygments.style import Style
from pygments.token import (
    Comment,
    Keyword,
    Name,
    Number,
    Operator,
    Punctuation,
    String,
    Text,
)


class ListingStyle(Style):
    styles = {
        Comment: "italic #b58b17",
        Keyword: "bold #496f98",
        Name.Label: "#626262",
        Number: BrandColors.RIVER_BLUE,
        Operator: BrandColors.BLACK,
        Punctuation: BrandColors.BLACK,
        String: BrandColors.DRAGON_FIRE,
        Text: BrandColors.BLACK,
    }
