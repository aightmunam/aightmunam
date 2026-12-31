"""Strokes that several things in the loft share."""

from .colors import BLUE, CHROME, GARNET, GLINT, IRON, STEEL, chrome
from .layer import Layer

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
