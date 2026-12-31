"""The sofa, the chairs and the coffee table."""

from .brushes import football, frame, legs, tube
from .canvas import Canvas
from .colors import (
    AMBER,
    BURGUNDY,
    CARAMEL,
    CHROME,
    CORAL,
    CREAM,
    GLINT,
    HERB,
    IRON,
    LEATHER,
    LEATHER_DARK,
    LEATHER_LIGHT,
    NAVY,
    OLIVE,
    OLIVE_LIGHT,
    RUST,
    SCREEN_BLUE,
    SCREEN_RED,
    SOOT,
    STEEL,
    TEAL,
    WHITE,
    mix,
)
from .layer import Layer
from .plan import CHAIR
from .scene import Activity

BOUCLE, BOUCLE_LIGHT, BOUCLE_DARK, BUTTON = "#e6dac7", "#f8f2e6", "#c6b69e", "#a5937a"
CUSHIONS = (
    (112, 79, BURGUNDY, "#97404d"),
    (118, 82, CARAMEL, "#e0a765"),
    (160, 80, OLIVE, OLIVE_LIGHT),
)
HEADPHONES = ".rrrr.", "r....r", "rr..rr", "rr..rr", "rr..rr"
CONTROLLER = ".ww...ww.", "wkwwwwwyw", "kkkwwwbwr", "wkwkwkwgw", "www...www", "ww.....ww"
CONTROLLER_COLORS = {
    "w": "#23262d",
    "k": "#8f98a6",
    "y": AMBER,
    "b": SCREEN_BLUE,
    "r": SCREEN_RED,
    "g": "#5fc27a",
}
PILE = TEAL, CORAL, CARAMEL, NAVY, OLIVE, BURGUNDY, "#e2a63c", "#8fb0b3", RUST, "#6b4a7a"
DAYS_PER_BOOK, STACK = 3, 5
ORCHID = (
    "..w.p..",
    ".wwpp..",
    ".pwwpw.",
    "..pwp..",
    "...l...",
    "..ll...",
    "...l.l.",
    "...ll..",
    "...l...",
)


def sofa(room: Canvas) -> None:
    """Deep modular sofa in cream boucle, every module tufted."""
    s = room.layer()
    for n in range(3):
        module(s, 108 + n * 22, 75, 22, 16)
    for x in (102, 170):
        module(s, x, 82, 9, 19)
    for n in range(3):
        module(s, 109 + n * 21, 89, 21, 12)
    s.rect(104, 100, 73, 3, BOUCLE_DARK)
    legs(s, (106, 172), 103, 2, w=3)
    for x, y, face, edge in CUSHIONS:
        frame(s, x, y, 9, 9, face, edge)
    s.rect(164, 90, 8, 11, LEATHER)  # A wool throw with a fringe.
    s.rect(164, 90, 8, 1, LEATHER_LIGHT)
    legs(s, (164, 166, 168, 170), 101, 2, w=1, color=LEATHER)
    room.led(s, 106, 105, 69, 1)
    if room.scene.doing is not Activity.MUSIC:
        s.art(171, 77, HEADPHONES, {"r": CORAL})


def module(s: Layer, x: int, y: int, w: int, h: int) -> None:
    """One soft block of the sofa, with a button in the middle."""
    for j in range(h):
        inset = max(0, 2 - min(j, h - 1 - j))
        color = BOUCLE_LIGHT if j < 2 else BOUCLE_DARK if j >= h - 2 else BOUCLE
        s.rect(x + inset, y + j, w - 2 * inset, 1, color)
    s.rect(x + w - 1, y + 2, 1, h - 4, BOUCLE_DARK)
    s.dot(x + w // 2, y + h // 2 - 1, BUTTON)
    s.rect(x + w // 2 - 1, y + h // 2, 3, 1, BOUCLE_DARK)


def barcelona_chair(room: Canvas) -> None:
    """Barcelona chair: designed for the German pavilion in Barcelona."""
    s = room.layer()
    x, y = CHAIR
    for q in range(11):
        for left, color in ((x + 1 + q * 2, GLINT), (x + 22 - q * 2, CHROME)):
            s.rect(left, y + 13 + q, 2, 1, color)
            s.rect(left, y + 14 + q, 2, 1, IRON)
    pad(s, x + 1, y, 23, 13)
    pad(s, x - 1, y + 13, 27, 5)
    room.cast(s)


def book_pile(room: Canvas) -> None:
    """What I read this month, on the floor next to the chair. It starts again on the first."""
    s = room.layer()
    for n, color in enumerate(PILE[: (room.scene.now.day - 1) // DAYS_PER_BOOK + 1]):
        stack, level = divmod(n, STACK)
        x = CHAIR[0] - 10 - stack * 11 + (0, 1, 0, 2, 1)[level]
        y, w = CHAIR[1] + 25 - level * 2, (9, 8, 9, 7, 8)[level]
        s.rect(x, y, w, 2, color)
        s.rect(x, y + 1, w, 1, mix(color, SOOT, 0.35))
        s.dot(x + 2 + level % 2 * 3, y, CREAM)
    room.cast(s)


def pad(s: Layer, x: int, y: int, w: int, h: int) -> None:
    """A leather pad with a grid of seams."""
    columns, rows = range(x + 4, x + w - 1, 5), range(y + 4, y + h - 1, 4)
    s.rect(x, y, w, h, LEATHER)
    s.rect(x, y, w, 1, LEATHER_LIGHT)
    s.rect(x, y + h - 1, w, 1, LEATHER_DARK)
    s.rect(x + w - 1, y, 1, h, LEATHER_DARK)
    for i in columns:
        s.rect(i, y + 1, 1, h - 2, LEATHER_DARK)
    for j in rows:
        s.rect(x, j, w, 1, LEATHER_DARK)
        for i in columns:
            s.dot(i, j, "#4f2a17")


def table(room: Canvas) -> None:
    """Round glass table with books, an orchid and the controller, unless I play."""
    s = room.layer()
    x = 222
    s.disc(x, 212, 9, 1.6, IRON)
    tube(s, x - 7, 206, 15, 6)
    s.disc(x, 206, 17, 3, IRON)
    s.disc(x, 205, 17, 3, CHROME)
    s.disc(x, 205, 16, 2.2, "#8fa0b4" if room.scene.dark else "#cfe0e6")
    for q in (-9, -8, -7, 3, 4):
        for j in range(3):
            s.dot(x + q + 1 - j, 204 + j, WHITE)
    s.rect(x - 15, 203, 10, 2, NAVY)
    s.rect(x - 15, 203, 10, 1, "#3e4d74")
    s.rect(x - 14, 201, 8, 2, "#e08a3c")
    if room.scene.doing is not Activity.CONSOLE:
        s.art(x - 4, 202, CONTROLLER, CONTROLLER_COLORS)
    s.rect(x + 7, 201, 4, 5, CHROME)
    s.rect(x + 10, 201, 1, 5, STEEL)
    s.art(x + 5, 192, ORCHID, {"w": "#fff6ea", "p": "#f0a3b4", "l": HERB})
    room.cast(s)


def beanbag(room: Canvas) -> None:
    """The leather beanbag in front of the TV."""
    s = room.layer()
    beanbag_body(s, 111, 7.7)
    s.disc(211, 107, 5, 2, LEATHER_LIGHT)
    legs(s, (207, 222), 119, 2)


def beanbag_body(s: Layer, y: int, height: float) -> None:
    """The leather from row `y` down, with a round top that rises `height` above it."""
    s.disc(215, y, 11.8, height, LEATHER)
    s.rect(203, y + 1, 25, 118 - y, LEATHER)
    s.rect(203, 118, 25, 1, LEATHER_DARK)


def spare_ball(room: Canvas) -> None:
    """The football on the floor, unless I play with it."""
    if room.scene.doing is not Activity.FOOTBALL:
        football(room.layer(), 282, 203)
