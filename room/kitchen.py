"""The kitchen and its island."""

import math

from .brushes import dome, tube
from .canvas import Canvas
from .colors import (
    BURGUNDY,
    CHROME,
    FLAME,
    GLINT,
    GRAPHITE,
    HERB,
    INK,
    IRON,
    LEATHER,
    LEATHER_LIGHT,
    OLIVE,
    OLIVE_DARK,
    OLIVE_LIGHT,
    PLANKS,
    STEEL,
    chrome,
    ramp,
)
from .layer import Layer
from .motion import Motion
from .plan import DOMES
from .scene import Season

SHEEN, CLAY, SAND = "#aab2bb", "#b96a45", "#e8dfd0"
FRIDGE = (
    CHROME,
    GLINT,
    GLINT,
    CHROME,
    SHEEN,
    SHEEN,
    CHROME,
    CHROME,
    GLINT,
    CHROME,
    SHEEN,
    STEEL,
    STEEL,
    IRON,
)
HOOD = GLINT, CHROME, CHROME, STEEL, STEEL, IRON
JARS = (44, CLAY), (47, SAND), (50, OLIVE), (77, SAND), (81, BURGUNDY), (85, CLAY)
HERBS = "...l..l..", ".l.ll.ll.", ".llll.ll.", "..lllll..", ".ll.lll.l", "..l.l.ll.", "...lll..."
CHAI, STEAM = "#c08a52", "#9aa5b1"
# The fruit of each season: its rows, then the colors of the skin, the blush and the leaf or stem.
CLEMENTINE = (".g..", "oooo", "oorr", ".rr."), ("#f28c28", "#d96a1c", "#5f8755")
STRAWBERRY = (".g..", "rrro", "oorr", ".rr."), ("#f0897a", "#d22f3a", "#5f8755")
MANGO = (".ooo.", "ooorr", "oorr.", ".oo.."), ("#f7bf3a", "#e2702f", "#5f8755")
APPLE = (".g..", "orrr", "rrrr", ".rr."), ("#e8a23c", "#b3262e", "#5a3827")
FRUIT = {
    Season.WINTER: CLEMENTINE,
    Season.SPRING: STRAWBERRY,
    Season.SUMMER: MANGO,
    Season.AUTUMN: APPLE,
}


def kitchen(room: Canvas) -> None:
    """The back row, then the island with its stools and lamps in front of it."""
    s = room.layer()
    tall_units(s)
    hood_and_shelves(room, s)
    counter(room, s)
    room.cast(s)
    stove(room)
    s = room.layer()
    island(room, s)
    stools(s, *((58, 76) if room.scene.exercising else (30, 47)))
    for x in DOMES:
        s.rect(x, 102, 1, 20, GRAPHITE)
        dome(s, x, 122, (2, 4, 5, 6, 6))
        room.led(s, x - 5, 127, 11, 1)
    room.cast(s)


def tall_units(s: Layer) -> None:
    """Tall cabinets and a steel fridge."""
    s.rect(12, 108, 16, 76, OLIVE)
    s.rect(12, 108, 1, 76, OLIVE_LIGHT)
    s.rect(27, 108, 1, 76, OLIVE_DARK)
    s.rect(12, 140, 16, 1, OLIVE_DARK)
    for x, color in enumerate(FRIDGE, 28):
        s.rect(x, 116, 1, 68, color)
    s.rect(28, 116, 14, 1, STEEL)
    s.rect(28, 146, 14, 1, IRON)
    s.rect(39, 124, 1, 14, IRON)
    s.rect(39, 150, 1, 10, IRON)


def hood_and_shelves(room: Canvas, s: Layer) -> None:
    """The hood between two floating shelves with jars."""
    for q in range(5, 11):
        s.rect(56 + q, 102, 1, 22, chrome(q / 16))
    for y, color in enumerate(HOOD):
        s.rect(60 - y, 122 + y, 8 + 2 * y, 1, color)
    for x, w in ((44, 8), (76, 12)):
        s.rect(x, 134, w, 1, STEEL)
        room.led(s, x, 135, w, 1)
    for x, color in JARS:
        s.rect(x, 130, 2, 4, color)


def counter(room: Canvas, s: Layer) -> None:
    """The back counter with herbs and the espresso machine."""
    s.rect(42, 158, 48, 2, "#f6f3ee")
    s.rect(42, 160, 48, 24, OLIVE)
    s.rect(42, 160, 48, 1, OLIVE_DARK)
    for x in (57, 73):
        s.rect(x, 161, 1, 23, OLIVE_DARK)
    s.rect(42, 182, 46, 2, "#2f3823")
    tube(s, 76, 147, 12, 11)
    s.rect(76, 147, 12, 1, GLINT)
    s.rect(78, 151, 8, 3, "#22252b")
    s.rect(80, 155, 3, 3, "#f7f3ea")
    s.dot(86, 149, "#ff5a4f", glow=True)
    s.rect(45, 152, 6, 6, CLAY)
    s.art(43, 145, HERBS, {"l": HERB})
    room.led(s, 42, 183, 48, 1)


def stove(room: Canvas) -> None:
    """A pan on the hob. In the late afternoon it is full of hot chai."""
    s = room.layer()
    s.rect(57, 157, 15, 1, INK)
    s.rect(60, 151, 9, 5, STEEL)
    s.rect(60, 151, 2, 5, GLINT)
    s.rect(61, 156, 7, 1, IRON)
    s.rect(69, 152, 5, 1, INK)
    if not room.scene.tea_time:
        return
    s.rect(60, 150, 9, 1, CHAI)
    for flame, x in zip(room.flip(0.6, glow=True), (61, 62), strict=True):
        flame.art(x, 156, ("f.f.f.",), {"f": FLAME})
    for n in range(3):
        steam = room.layer(Motion.RISE, delay=n * 1.6)
        steam.art(61 + n * 3, 141 + n % 2 * 2, (".oo", "oo.", ".oo", "oo."), {"o": STEAM})


def island(room: Canvas, s: Layer) -> None:
    """A marble island with waterfall ends and a bowl of fruit."""
    for y in range(172, 202):
        for x in range(20, 74):
            if y < 176 or x < 24 or x > 69:
                s.dot(x, y, marble(x, y))
            elif y < 200:
                s.dot(x, y, PLANKS[x % 4])
    s.rect(20, 176, 54, 1, "#cfc7bd")
    room.led(s, 24, 177, 46, 1)
    s.disc(62, 170, 6, 2, LEATHER)
    rows, (skin, blush, leaf) = FRUIT[room.scene.season]
    for x, y in ((60, 164), (57, 166), (63, 166), (60, 167)):
        s.art(x, y, rows, {"o": skin, "r": blush, "g": leaf})
    s.rect(57, 170, 11, 1, LEATHER_LIGHT)
    s.rect(58, 171, 9, 1, LEATHER)


def marble(x: int, y: int) -> str:
    """The veins of the island."""
    vein = abs(math.sin((x * 0.9 - y * 0.7) * 0.2 + math.sin(y * 0.3) * 1.4))
    return ramp(vein, ((0.09, "#a9a19b"), (0.25, "#e2dcd4")), "#f7f4ef")


def stools(s: Layer, *places: int) -> None:
    """Leather stools on chrome feet. I move them out of the way to exercise."""
    for x in places:
        s.rect(x, 180, 13, 3, LEATHER)
        s.rect(x, 180, 13, 1, LEATHER_LIGHT)
        s.rect(x + 6, 183, 1, 21, STEEL)
        s.rect(x + 5, 183, 1, 21, GLINT)
        s.rect(x + 2, 194, 9, 1, CHROME)
        s.rect(x + 1, 204, 11, 1, CHROME)
        s.rect(x + 1, 205, 11, 1, IRON)
