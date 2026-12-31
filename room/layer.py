"""One sheet of pixels, and the ways to draw on it."""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from .motion import Motion
from .pixels import Point, glyph


@dataclass
class Layer:
    """A grid of pixels, moved by `offset`. Glowing pixels ignore the room light."""

    motion: Motion | None = None
    style: str = ""
    raw: str = ""  # Finished SVG, drawn on top of the pixels.
    clip: str = ""  # Id of the clip path that cuts the layer.
    glow: bool = False  # What a new pixel does, unless the call says otherwise.
    shell: bool = False  # True for the walls and floors, which take shadows.
    offset: Point = (0, 0)
    cells: dict[Point, tuple[str, bool]] = field(default_factory=dict)

    def dot(self, x: int, y: int, color: str, *, glow: bool | None = None) -> None:
        """Set one pixel."""
        self.cells[x, y] = (color, self.glow if glow is None else glow)

    def rect(self, x: int, y: int, w: int, h: int, color: str, *, glow: bool | None = None) -> None:
        """Fill a rectangle."""
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.dot(i, j, color, glow=glow)

    def art(
        self,
        x: int,
        y: int,
        rows: Sequence[str],
        palette: Mapping[str, str],
        *,
        glow: bool | None = None,
    ) -> None:
        """Draw rows of characters. A character that the palette does not have stays empty."""
        for j, row in enumerate(rows):
            for i, char in enumerate(row):
                if char in palette:
                    self.dot(x + i, y + j, palette[char], glow=glow)

    def disc(
        self, cx: float, cy: float, rx: float, ry: float, color: str, *, glow: bool | None = None
    ) -> None:
        """Fill an ellipse."""
        for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
            for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.dot(x, y, color, glow=glow)

    def text(self, x: int, y: int, word: str, color: str) -> None:
        """Write a word in the small font."""
        for n, char in enumerate(word):
            for i, j in glyph(char):
                self.dot(x + n * 4 + i, y + j, color)
