"""Colors that more than one thing in the loft uses, and how to mix them."""

from collections.abc import Sequence
from functools import cache

# Chrome, light to dark.
GLINT, CHROME, STEEL, IRON = "#f7fafc", "#c3cad1", "#838c97", "#3f4650"

WHITE, IVORY, CREAM, LINEN = "#ffffff", "#f4efe2", "#efe2c6", "#f1ece1"
INK, SOOT, GRAPHITE = "#1b1d21", "#2b2523", "#30353d"
GOLD, AMBER, FLAME = "#e2b65c", "#ffd27a", "#ffb03b"
RED, CORAL, ORANGE, RUST, TERRACOTTA = "#c62f28", "#d8412f", "#d8622e", "#c4512f", "#e2a593"
BURGUNDY, OXBLOOD, NAVY, TEAL = "#7a2e3a", "#5e1a22", "#27324f", "#1f5a66"
OLIVE, OLIVE_LIGHT, OLIVE_DARK, HERB = "#54623f", "#6b7b53", "#3b462c", "#5b7f4e"
CARAMEL, LEATHER, LEATHER_LIGHT, LEATHER_DARK = "#c98a4a", "#a9623a", "#cc8a5c", "#7a4326"
WOOD, WOOD_DARK, WOOD_LIGHT, WALNUT = "#8a5a3c", "#5a3827", "#a9724e", "#6e4630"
BLUE, GARNET = "#1b4f9c", "#a01c44"  # FC Barcelona.
PLANKS = "#5d3b2a", "#7b5039", "#865a41", "#7b5039"
SHEET, SOLE = "#ead9c4", "#1d1613"  # The turned-down blanket, and the sole of a shoe.
LEAF = "#3d5c3b", "#4c7046", "#5f8755", "#76a068"

WARM = "#ffcf94"  # LED strips and lamps.
HALO = "#ffc98a"  # Lamp light on glass and polish.
SCREEN_RED, SCREEN_BLUE = "#e4483c", "#4fa3ff"  # Games and their controller.
NEON = "#ff5a24"  # The light around the tall mirror.


@cache
def rgb(color: str) -> tuple[int, int, int]:
    """Split "#rrggbb" into three numbers."""
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def mix(a: str, b: str, share: float) -> str:
    """Color `a` with `share` of color `b` in it."""
    pairs = zip(rgb(a), rgb(b), strict=True)
    return "#" + "".join(f"{round(p + (q - p) * share):02x}" for p, q in pairs)


def chrome(t: float) -> str:
    """The reflection on a chrome tube, from its left edge (0) to its right edge (1)."""
    return (CHROME, GLINT, GLINT, CHROME, STEEL, IRON, STEEL, CHROME)[int(t * 7.99) % 8]


def ramp(value: float, steps: Sequence[tuple[float, str]], last: str) -> str:
    """The color of the first step that `value` is below, or `last`."""
    return next((color for limit, color in steps if value < limit), last)
