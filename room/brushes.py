"""Strokes that several things in the loft share."""

from .colors import BLUE, CHROME, GARNET, GLINT, IRON, STEEL, chrome
from .layer import Layer
from .pixels import Point

FOOTBALL = ("..kww..", ".wwwwk.", "kwwkwww", "wwkkkww", "wwkkkwk", ".wwwww.", "..kww..")


def frame(s: Layer, x: int, y: int, w: int, h: int, face: str = STEEL, edge: str = GLINT) -> None:
    """A flat box with light on its top and left edges."""
    s.rect(x, y, w, h, face)
    s.rect(x, y, w, 1, edge)
    s.rect(x, y, 1, h, edge)


def tube(s: Layer, x: int, y: int, w: int, h: int) -> None:
    """An upright chrome tube."""
    for q in range(w):
        s.rect(x + q, y, 1, h, chrome(q / w))


def pole(s: Layer, x: int, y: int, h: int) -> None:
    """A thin chrome pole."""
    for q, color in enumerate((GLINT, CHROME, IRON)):
        s.rect(x + q, y, 1, h, color)


def dome(s: Layer, cx: int, y: int, halves: tuple[int, ...]) -> None:
    """A chrome lamp shade, one row per half width."""
    for row, half in enumerate(halves):
        tube(s, cx - half, y + row, 2 * half + 1, 1)


def legs(s: Layer, xs: tuple[int, ...], y: int, h: int, *, w: int = 2, color: str = CHROME) -> None:
    """Short feet, one at each x."""
    for x in xs:
        s.rect(x, y, w, h, color)


def barca_stripes(s: Layer, x: int, y: int, w: int, h: int) -> None:
    """The stripes of the Barcelona shirt."""
    for i in range(w):
        s.rect(x + i, y, 1, h, BLUE if i // 2 % 2 else GARNET)


def football(s: Layer, x: int, y: int) -> None:
    """A football."""
    s.art(x, y, FOOTBALL, {"w": "#f7f5ef", "k": "#22222a"})


def slant(s: Layer, start: Point, end: Point, w: int, color: str) -> None:
    """A sloping bar, `w` pixels wide, between two left edges."""
    (x0, y0), (x1, y1) = start, end
    steps = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(steps + 1):
        s.rect(round(x0 + (x1 - x0) * i / steps), round(y0 + (y1 - y0) * i / steps), w, 1, color)
