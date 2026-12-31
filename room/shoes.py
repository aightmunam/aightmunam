"""Shoes: sneakers, boots and loafers."""

from typing import NamedTuple

from .canvas import Canvas
from .colors import (
    CARAMEL,
    CHROME,
    CREAM,
    GLINT,
    GOLD,
    LEATHER_DARK,
    LINEN,
    NAVY,
    OLIVE,
    ORANGE,
    OXBLOOD,
    RED,
    SOLE,
    SOOT,
    STEEL,
    WALNUT,
    WHITE,
    WOOD_LIGHT,
)
from .layer import Layer

# "a" is the upper, "b" the trim, "w" the light parts and "c" the sole.
CUTS = {
    "high": (
        "..aaa.....",
        "..abaa....",
        "..aabw....",
        "..aaawa...",
        ".aabbbwaaa",
        ".aabbbbaaa",
        "wwwwwwwwww",
    ),
    "runner": (
        "..aa......",
        ".aaaw.....",
        ".abbaw....",
        "aabbbbaaa.",
        "aaaabbbaaa",
        "wwwwwwwwww",
        "cc.cccc.cc",
    ),
    "boot": (
        "..aaaaa...",
        "..aaaba...",
        "..aaaab...",
        "..aaaba...",
        "..aaaaaa..",
        "..aaaaaaaa",
        "..aaaaaaaa",
        "..cccccccc",
        "..cc..cccc",
    ),
    "chelsea": (
        "..aaaa....",
        "..abba....",
        "..abba....",
        "..abba....",
        "..aaaaaa..",
        "..aaaaaaaa",
        "..cccccccc",
        "..cc......",
    ),
    "loafer": ("..aa......", "..aabb....", "..aaabbaa.", "..aaawwaaa", "..cccccccc", "..cc......"),
}
BLACK = "#0f0c0b"


class Shoe(NamedTuple):
    """One shoe: its cut and its colors."""

    cut: str
    upper: str
    trim: str
    light: str = "#f6f1e6"
    sole: str = SOLE

    def draw(self, s: Layer, x: int, floor: int) -> None:
        """Stand the shoe on the row `floor`."""
        rows = CUTS[self.cut]
        palette = {"a": self.upper, "b": self.trim, "w": self.light, "c": self.sole}
        s.art(x, floor - len(rows), rows, palette)


LEDGE = (
    (290, Shoe("high", RED, "#1c1a1e")),
    (302, Shoe("boot", CARAMEL, LEATHER_DARK)),
    (315, Shoe("loafer", "#7a3f22", "#a5622f", GOLD)),
    (329, Shoe("runner", "#2f6470", LINEN, WHITE, ORANGE)),
)
RACK = (  # Top of each compartment, its floor, and the two shoes in it.
    (143, 151, Shoe("runner", ORANGE, LINEN, sole=CARAMEL), Shoe("high", NAVY, CREAM)),
    (
        152,
        162,
        Shoe("chelsea", "#5a2f1e", SOLE, sole=BLACK),
        Shoe("boot", SOOT, GOLD, sole=BLACK),
    ),
    (
        163,
        170,
        Shoe("loafer", OXBLOOD, "#8a2f36", GOLD, BLACK),
        Shoe("loafer", "#1d1a1e", "#3a353c", GOLD, BLACK),
    ),
    (171, 180, Shoe("runner", OLIVE, "#e8c07a", sole=CARAMEL), Shoe("high", LINEN, RED)),
)


def shoe_ledge(room: Canvas) -> None:
    """The best pairs, on a lit ledge under the Tool canvas."""
    s = room.layer()
    s.rect(289, 107, 52, 2, WALNUT)
    s.rect(289, 107, 52, 1, WOOD_LIGHT)
    room.led(s, 290, 109, 50, 1)
    for x, shoe in LEDGE:
        shoe.draw(s, x, 107)


def shoe_rack(room: Canvas) -> None:
    """Chrome shoe rack beside the guitar."""
    s = room.layer()
    left, top, w = 157, 142, 25
    s.rect(left, top, w, 39, "#c79a68")
    s.rect(left, top, 1, 40, CHROME)
    s.rect(left + w - 1, top, 1, 40, STEEL)
    s.rect(left, top, w, 1, GLINT)
    for ceiling, floor, *pair in RACK:
        s.rect(left + 1, floor, w - 2, 1, CHROME)
        room.led(s, left + 1, ceiling, w - 2, 1)
        for n, shoe in enumerate(pair):
            shoe.draw(s, left + 1 + n * 12, floor)
    room.cast(s)
