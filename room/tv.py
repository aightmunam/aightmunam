"""The TV on its bench, and what is on."""

import math

from .brushes import legs
from .canvas import Canvas
from .colors import (
    AMBER,
    BLUE,
    BURGUNDY,
    CARAMEL,
    CHROME,
    GARNET,
    GLINT,
    INK,
    IVORY,
    SCREEN_BLUE,
    SCREEN_RED,
    STEEL,
    TERRACOTTA,
    WHITE,
)
from .pixels import SCALE
from .scene import Activity

X, Y, WIDE, HIGH = 193, 51, 44, 25  # The screen.

BENCH, GAP, CONSOLE_WHITE, STICK = "#f4efe6", "#d3c9ba", "#f4f4f4", "#c9a27a"
MUSHROOM = (  # Width of each row of the shade, and its color with the light on and off.
    (5, "#e8702c", "#d9622c"),
    (9, "#ff9a4a", "#e07a3e"),
    (11, "#ff9a4a", "#d9622c"),
    (11, "#ffd08a", "#e07a3e"),
    (11, "#ffd08a", "#d9622c"),
)
HERO = ".hh.", ".ss.", "bbbb", ".bb.", ".bb."
SLIME, SLIME_COLORS = ".ppp.", {"p": "#b06bff", "k": "#1c1230"}
GRASS, GRASS_DARK, CHALK = "#3c9a4c", "#348a43", "#d8f0d8"
EVENING = "#1a1838", "#252049", "#3a2a5c", "#5a3a66", "#5a3a66"
CLOAK = "..h..", ".hhh.", ".ccc.", "ccccc", "ccccc", "ccccc"
LOG = "#6b4a34"
FIRE = (".o...", ".oy..", "oyyo.", ".yyo."), ("...o.", "..yo.", ".oyyo", ".oyy.")


def tv(room: Canvas) -> None:
    """The TV with the light behind it. The bench holds the console and a mushroom lamp."""
    scene = room.scene
    lit = scene.lamps_on
    s = room.layer()
    if lit:
        s.rect(191, 49, 48, 29, "#ff9a5a", glow=True)
    s.rect(192, 50, 46, 27, "#0f1013")
    s.rect(X, Y, WIDE, HIGH, "#1a1c21")
    s.rect(214, 88, 5, 4, CHROME)
    s.rect(215, 86, 3, 3, GLINT)
    for y, (w, on, off) in enumerate(MUSHROOM, 80):
        s.rect(216 - w // 2, y, w, 1, on if lit else off, glow=lit)
    for q in range(9):
        s.rect(222 + q, 66 - q, 2, 1, "#2b2f38")
    s.rect(190, 92, 49, 9, BENCH)
    s.rect(190, 92, 49, 1, WHITE)
    legs(s, (206, 222), 93, 8, w=1, color=GAP)
    s.rect(190, 101, 49, 1, CHROME)
    legs(s, (192, 235), 102, 3, color=STEEL)
    room.led(s, 192, 102, 43, 1)
    s.rect(195, 88, 6, 4, CONSOLE_WHITE)
    s.rect(198, 88, 1, 4, INK)
    s.dot(198, 88, SCREEN_BLUE if scene.awake else "#6b6f78", glow=scene.awake)
    s.rect(229, 86, 5, 6, BURGUNDY)
    s.rect(230, 81, 1, 5, STICK)
    s.rect(232, 79, 1, 7, STICK)
    if scene.doing is Activity.CONSOLE:
        screen_rpg(room)
    elif scene.doing is Activity.MATCH:
        screen_match(room)
    elif scene.awake:
        screen_idle(room)


def screen_rpg(room: Canvas) -> None:
    """A role-playing game: the hero hits a slime."""
    s = room.layer(glow=True)
    s.rect(X, Y, WIDE, 17, "#3f8f5a")
    for x, y in ((196, 54), (201, 61), (230, 54), (233, 62), (214, 53)):
        s.disc(x, y, 2, 2, "#23633c")
    s.rect(X, 68, WIDE, 8, "#1c2340")
    s.rect(195, 70, 16, 1, SCREEN_RED)
    s.rect(195, 73, 11, 1, SCREEN_BLUE)
    s.rect(217, 70, 16, 1, IVORY)
    s.rect(217, 73, 12, 1, IVORY)
    s.art(205, 57, HERO, {"h": TERRACOTTA, "s": "#f0c9a0", "b": "#b03a48"})
    a, b = room.flip(0.9, glow=True)
    a.art(221, 58, (SLIME, "pkpkp", "ppppp"), SLIME_COLORS)
    b.art(220, 59, ("ppkpkpp", "ppppppp"), SLIME_COLORS)
    b.rect(210, 57, 5, 1, WHITE)
    b.rect(214, 58, 2, 1, WHITE)


def screen_match(room: Canvas) -> None:
    """Barcelona, live."""
    s = room.layer(glow=True)
    for n in range(WIDE // 4):
        s.rect(X + n * 4, Y, 4, HIGH, GRASS if n % 2 else GRASS_DARK)
    s.rect(215, Y, 1, HIGH, CHALK)
    s.rect(193, 58, 5, 11, CHALK)
    s.rect(193, 59, 4, 9, GRASS_DARK)
    s.rect(232, 58, 5, 11, CHALK)
    s.rect(233, 59, 4, 9, GRASS)
    for moving, shift in zip(room.flip(1.6, glow=True), (0, 2), strict=True):
        for x, y in ((202, 55), (208, 66), (212, 60), (222, 56), (226, 68)):
            moving.rect(x + shift, y, 1, 2, GARNET)
            moving.rect(x + shift + 1, y, 1, 2, BLUE)
        for x, y in ((205, 61), (218, 70), (224, 62), (229, 57)):
            moving.rect(x - shift, y, 2, 2, "#f4f4f4")
    room.slide(14 * SCALE, 3, 14).dot(212, 64, WHITE)


def screen_idle(room: Canvas) -> None:
    """A saved game waiting on the TV: a camp fire under two moons."""
    s = room.layer(glow=True)
    for y in range(HIGH):
        s.rect(X, Y + y, WIDE, 1, EVENING[y // 5])
    for x, y in ((196, 53), (203, 56), (210, 52), (224, 55), (219, 58), (233, 59), (199, 61)):
        s.dot(x, y, "#cfc8ee")
    s.disc(229, 56, 2.4, 2.4, "#f0d9b0")
    s.disc(222, 53, 1, 1, "#c98aa0")
    for x in range(WIDE):
        h = int(5 + 3 * math.sin(x * 0.23) + 2 * math.sin(x * 0.61 + 1))
        s.rect(X + x, 68 - h, 1, h, "#2a2145")
    s.rect(X, 67, WIDE, 9, "#17142b")
    s.art(199, 60, CLOAK, {"h": CARAMEL, "c": BURGUNDY})
    s.rect(207, 65, 5, 1, LOG)
    for moving, half, flame in zip(room.flip(0.8, glow=True), (5, 4), FIRE, strict=True):
        moving.disc(209, 66, half, 1.4, "#5a3324")
        moving.rect(207, 65, 5, 1, LOG)
        moving.art(207, 61, flame, {"o": "#f07a34", "y": AMBER})
    room.layer(glow=True).text(199, 70, "CONTINUE", "#f3e4c8")
