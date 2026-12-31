"""The bookcase: a shelf for each kind of book, a small round door, and a dragon on top."""

import math
from typing import NamedTuple

from .canvas import Canvas
from .colors import (
    BURGUNDY,
    CARAMEL,
    CREAM,
    FLAME,
    GOLD,
    LEATHER_DARK,
    LINEN,
    NAVY,
    OLIVE,
    ORANGE,
    OXBLOOD,
    RED,
    RUST,
    WALNUT,
    WHITE,
    WOOD,
    mix,
    ramp,
)
from .layer import Layer
from .motion import Motion


class Book(NamedTuple):
    """The spine of one book. `band` is the color of the two bands on it."""

    w: int
    h: int
    color: str
    band: str = ""


LEFT, TOP = 162, 36
BACK, BRICK_RED, APRICOT, DRAGON = "#2a1b16", "#b8431f", "#e8c07a", "#4f8f57"
SHELVES = (38, 50), (52, 66), (68, 80), (82, 93), (95, 102)  # Top and floor of each.
UPRIGHTS = 20, 9, 18, 10  # One in each shelf but the lowest.

SCIENCE_FICTION = (
    Book(2, 10, "#1f3b4d"),
    Book(3, 11, "#2f6470", CREAM),
    Book(2, 9, "#4f93a0"),
    Book(2, 11, "#16283c", GOLD),
    Book(3, 10, "#d9d2c0", RUST),
    Book(2, 8, "#2f6470"),
    Book(3, 11, NAVY, GOLD),
    Book(2, 9, "#6fb0b5"),
)
FANTASY = (
    Book(4, 13, OXBLOOD, GOLD),
    Book(3, 12, BURGUNDY, GOLD),
    Book(4, 13, "#2d2436", GOLD),
    Book(3, 11, "#8e5a2a", CREAM),
    Book(4, 13, OXBLOOD, GOLD),
)
PAPERBACKS = (
    Book(2, 10, ORANGE),
    Book(2, 11, "#e9a04e"),
    Book(3, 9, CREAM, RUST),
    Book(2, 11, BRICK_RED),
    Book(2, 10, APRICOT),
)
LOWEST = (
    Book(4, 6, "#3f5a46", GOLD),
    Book(3, 7, OLIVE),
    Book(3, 6, "#8fa06a"),
    Book(4, 7, "#2f4636", CREAM),
    Book(2, 6, APRICOT),
    Book(3, 7, CARAMEL),
    Book(4, 6, LEATHER_DARK, GOLD),
    Book(3, 7, BRICK_RED),
    Book(2, 6, CREAM),
)

ROCKET = (
    "..w..",
    ".www.",
    ".wbw.",
    ".www.",
    ".www.",
    ".rwr.",
    "rrwrr",
    "r.o.r",
    ".kkk.",
    ".kkk.",
    ".kkk.",
)
DROID = "..sss..", ".bskkb.", ".sbsrs.", "wbbbbbw", "wwwbwww", "wwbwbww", "w.www.w", "ss...ss"
SKULL = ".www.", "wkwkw", "wwkww", ".w.w."
DRAGON_ART = (
    "..............h.h..",
    ".......mm......gggg",
    "......mmmm....ggygg",
    "..mm.mmmmm...ggg.gg",
    ".mmmmmmmm.g.ggg....",
    "..mmmmmgggggggg....",
    "....gggggggggg.....",
    "g..ggggllllggg.....",
    "gggggll.gg..gg.....",
    ".ggg....ggg.ggg....",
)
TAIL = 1, 0, -1, -1, -1, -2, -2, -2, -1, -1, 0  # Offset of each row, down the side.


def bookcase(room: Canvas) -> None:
    """Uneven walnut bookcase."""
    s = room.layer()
    case(room, s)
    books(s, 1, 50, SCIENCE_FICTION)
    rocket_colors = {"w": LINEN, "b": "#4fa3c0", "r": "#d8492c", "o": FLAME, "k": "#4a4e56"}
    s.art(LEFT + 23, 39, ROCKET, rocket_colors)
    seeing_stone(room, s)
    s = room.layer()
    books(s, 10, 66, FANTASY)
    books(s, 1, 80, PAPERBACKS)
    round_door(room, s)
    curios(s)
    books(s, 1, 102, LOWEST)
    dragon(s)
    room.cast(s)


def case(room: Canvas, s: Layer) -> None:
    """The case, with a light in each shelf."""
    s.rect(LEFT, TOP, 30, 68, WALNUT)
    s.rect(LEFT, TOP, 30, 1, WOOD)
    s.rect(LEFT, TOP, 1, 68, WOOD)
    s.rect(LEFT + 1, TOP + 1, 28, 66, BACK)
    for top, floor in SHELVES:
        s.rect(LEFT + 1, floor, 28, 2, WALNUT)
        s.rect(LEFT + 1, floor, 28, 1, WOOD)
        room.led(s, LEFT + 1, top - 1, 28, 1)
    for x, (top, floor) in zip(UPRIGHTS, SHELVES, strict=False):
        s.rect(LEFT + x, top - 1, 1, floor - top + 1, WOOD)


def books(s: Layer, x: int, floor: int, row: tuple[Book, ...]) -> None:
    """A row of books that starts `x` pixels into the case."""
    left = LEFT + x
    for w, h, color, band in row:
        s.rect(left, floor - h, w, h, color)
        s.rect(left, floor - h, 1, h, mix(color, WHITE, 0.16))
        if band:
            s.rect(left, floor - h + 2, w, 1, band)
            s.rect(left, floor - 3, w, 1, band)
        left += w


def seeing_stone(room: Canvas, s: Layer) -> None:
    """A stone that glows on its golden foot."""
    s.rect(LEFT + 3, 64, 5, 2, GOLD)
    s.disc(LEFT + 5, 60, 3, 3, "#b8401e", glow=True)
    s.disc(LEFT + 5, 60, 2, 2, "#ff8a3c", glow=True)
    room.layer(Motion.TWINKLE, glow=True).rect(LEFT + 4, 58, 2, 3, "#ffe2a0")


def round_door(room: Canvas, s: Layer) -> None:
    """A leaning book, and a small round green door with light around it."""
    for k in range(10):
        s.rect(LEFT + 13 + k // 3, 70 + k, 2, 1, CARAMEL)
    for y in range(68, 80):
        for x in range(LEFT + 19, LEFT + 29):
            away = math.hypot(x - (LEFT + 23.5), (y - 74) * 0.95)
            color = ramp(away, ((3.6, "#3f7a46"), (4.6, GOLD)), "#4a3a2c")
            lit = 3.6 <= away < 4.6 and room.scene.lamps_on
            s.dot(x, y, color if y < 79 else "#7d8a5a", glow=lit)
    s.rect(LEFT + 23, 71, 1, 7, "#2f5d36")
    s.dot(LEFT + 25, 74, GOLD, glow=True)


def curios(s: Layer) -> None:
    """A Star Wars droid, and a skull on a flat stack of books."""
    s.art(LEFT + 2, 84, DROID, {"w": CREAM, "b": "#2f6fd0", "s": "#b9c2cc", "k": BACK, "r": RED})
    for y, x, w, color in ((91, 11, 16, NAVY), (89, 12, 14, BURGUNDY), (87, 11, 13, OLIVE)):
        s.rect(LEFT + x, y, w, 2, color)
        s.rect(LEFT + x + 2, y, 1, 2, GOLD)
        s.rect(LEFT + x + w - 1, y, 1, 2, CREAM)
    s.art(LEFT + 14, 82, SKULL, {"w": CREAM, "k": BACK})


def dragon(s: Layer) -> None:
    """The dragon lies on top, its tail down the side."""
    scales = {"g": DRAGON, "l": "#c9c27a", "m": RUST, "h": CREAM, "y": "#ffd34d"}
    s.art(LEFT + 2, 24, DRAGON_ART, scales)
    for k, x in enumerate(TAIL):
        s.rect(LEFT + x, 33 + k, 2 if k < 6 else 1, 1, DRAGON)
    s.rect(LEFT - 1, 43, 3, 1, RUST)
