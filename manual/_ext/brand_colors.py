from enum import StrEnum


class BrandColors(StrEnum):
    MIDNIGHT_BLUE = "#1d2c78"
    RIVER_BLUE = "#6ba7bb"
    FERN_GREEN = "#44a348"
    MANGO = "#fdbb3a"
    BURNT_ORANGE = "#f1632b"
    DRAGON_FIRE = "#ee4025"
    BLACK = "#000000"

    @property
    def css_name(self) -> str:
        return self.name.lower().replace("_", "-")

    @property
    def latex_name(self) -> str:
        return self.name.lower().replace("_", "")
