"""What hangs on the walls."""

import math
from zoneinfo import ZoneInfo

from .brushes import barca_stripes, frame
from .canvas import Canvas
from .colors import BLUE, CHROME, CORAL, FLAME, IVORY, RUST, SOOT, TEAL, TERRACOTTA, WOOD_DARK, ramp
from .layer import Layer

NIGHT_PAPER, FLAG_GREEN, FLAG_WHITE, SHIRT_PAPER = "#17343f", "#0d5a34", "#f4f2ea", "#ece6d8"
BARCA_GOLD = "#edbb00"
TRUCK_ART = (  # The left half. The right half mirrors it.
    "......y",
    "..y..yr",
    ".yryyrr",
    "yyyyyyy",
    "yrbrbrb",
    "yyyyyyy",
    "ytttttt",
    "rttttpp",
    "yttppww",
    "rttpwyy",
    "yttppww",
    "rtgttpp",
    "yggttgg",
    "rtggggg",
    "ytttttg",
    "yyyyyyy",
    "obobobo",
    "yyyyyyy",
    "rnnnnnn",
    "ynwwwnn",
    "rwwkkwn",
    "ynwwwnn",
    "rnnnnnn",
    "yyyyyyy",
    "yrwrwrw",
    "yyyyyyy",
    "s.s.s.s",
    "s...s..",
)
TRUCK_PAINT = {
    "y": "#f6c22f",
    "r": "#d3222a",
    "b": "#1f6fc4",
    "t": "#d3222a",
    "p": "#ff9db8",
    "w": "#fff7e6",
    "g": "#7cc243",
    "o": "#ee7a22",
    "n": "#8c1220",
    "k": SOOT,
    "s": CHROME,
}
POSTER_RED = "#c22a26"
HELMET = (  # The left half and the middle. The right half mirrors it.
    "....kkkk",
    "...khkkk",
    "..khkkkk",
    "..khkkkk",
    ".kkkkkkk",
    ".kggggkk",
    ".kreeegk",
    ".kkeeekk",
    ".kkkkkgg",
    "kkkkkgks",
    "kkkkgsks",
    "kkkgksks",
    "kkkkgggg",
    "kk.kkkkk",
    "k...kkkk",
)
HELMET_PAINT = {
    "k": "#14121a",
    "h": "#6d7488",
    "g": "#4a4f60",
    "e": POSTER_RED,
    "r": "#7c1614",
    "s": "#b9c2cc",
}
CENTER, VOID, PUPIL = "#f3e4c8", "#241a2c", "#14121a"
SPIRAL = (0.55, RUST), (0.9, "#e9a04e"), (1.1, "#f0d9b0"), (1.6, "#5b2740")


def frames(room: Canvas) -> None:
    """Chrome frames for the two prints and the shirt."""
    s = room.layer()
    for x, y, w, h in ((14, 11, 27, 25), (15, 38, 26, 21), (296, 67, 26, 21)):
        frame(s, x, y, w, h)


def paper(s: Layer, x: int, y: int, color: str) -> None:
    """The paper of a small print, with a thin dark edge."""
    s.rect(x, y, 24, 19, "#1d1b1b")
    s.rect(x + 1, y + 1, 22, 17, color)


def zeppelin_print(room: Canvas) -> None:
    """Led Zeppelin: an airship over mountains."""
    s = room.layer()
    s.rect(29, 22, 23, 21, "#eeeae0")
    s.rect(30, 23, 21, 19, TEAL)
    s.disc(45, 28, 3.2, 3.2, "#f0c9bd")
    s.disc(40, 31, 8, 3, SOOT)
    s.rect(31, 28, 2, 7, SOOT)
    s.rect(38, 34, 5, 2, SOOT)
    s.rect(34, 30, 12, 1, "#6d625c")
    s.art(
        30,
        38,
        [
            "...o.......o.........",
            "..ooo.o...ooo...o..o.",
            ".ooooooo.ooooo.oooooo",
            "ooooooooooooooooooooo",
        ],
        {"o": "#12333c"},
    )
    room.cast(s)


def star_wars_print(room: Canvas) -> None:
    """Star Wars: a black helmet on red."""
    s = room.layer()
    paper(s, 168, 11, POSTER_RED)
    s.art(172, 13, [half + half[-2::-1] for half in HELMET], HELMET_PAINT)
    room.cast(s)


def rocket_print(room: Canvas) -> None:
    """Science fiction: a rocket leaving a ringed planet."""
    s = room.layer()
    paper(s, 195, 11, NIGHT_PAPER)
    for x, y in ((198, 14), (203, 26), (214, 25), (216, 18), (207, 13), (199, 21)):
        s.dot(x, y, IVORY)
    s.disc(204, 21, 3.4, 3.4, TERRACOTTA)
    s.rect(198, 21, 13, 1, "#f1d7a0")
    s.art(
        212,
        14,
        [".w.", "www", "wbw", "www", "rwr", ".o."],
        {"w": "#ececec", "b": "#3b82c4", "r": CORAL, "o": FLAME},
    )
    room.cast(s)


def flag(room: Canvas) -> None:
    """Pakistan."""
    s = room.layer()
    s.rect(108, 14, 22, 15, FLAG_GREEN)
    s.rect(108, 14, 6, 15, FLAG_WHITE)
    s.disc(121.5, 21, 4.3, 4.3, FLAG_WHITE)
    s.disc(123, 20, 3.7, 3.7, FLAG_GREEN)
    s.art(123, 17, [".o.", "ooo", ".o."], {"o": FLAG_WHITE})
    room.cast(s)


def football_shirt(room: Canvas) -> None:
    """Barcelona shirt in a frame."""
    s = room.layer()
    s.rect(268, 13, 23, 28, WOOD_DARK)
    s.rect(269, 14, 21, 26, SHIRT_PAPER)
    barca_stripes(s, 273, 17, 13, 20)
    for x in (270, 286):
        s.rect(x, 18, 3, 6, BLUE)
        s.rect(x, 24, 3, 1, BARCA_GOLD)
    s.rect(277, 17, 5, 1, BARCA_GOLD)
    s.rect(278, 17, 3, 2, SHIRT_PAPER)
    room.cast(s)


def truck_art(room: Canvas) -> None:
    """A painted panel from a Pakistani truck: a crown, a flower, two eyes and a chain fringe."""
    s = room.layer()
    s.art(98, 112, [half + half[::-1] for half in TRUCK_ART], TRUCK_PAINT)
    room.cast(s)


def lahore_clock(room: Canvas) -> None:
    """The time in Pakistan: two hands, and a dark face at night."""
    x, y = 118, 40
    there = room.scene.now.astimezone(ZoneInfo("Asia/Karachi"))
    night = not 6 <= there.hour < 19
    s = room.layer()
    s.disc(x, y, 7.4, 7.4, SOOT)
    s.disc(x, y, 6.3, 6.3, "#26345c" if night else IVORY)
    ink = IVORY if night else SOOT
    for dx, dy in ((0, -6), (6, 0), (0, 6), (-6, 0)):
        s.dot(x + dx, y + dy, ink)
    for turn, length, color in (
        (there.minute / 60, 5, ink),
        ((there.hour % 12 + there.minute / 60) / 12, 3, "#e0453a"),
    ):
        angle = math.radians(turn * 360 - 90)
        for r in range(length + 1):
            s.dot(round(x + math.cos(angle) * r), round(y + math.sin(angle) * r), color)
    room.cast(s)


def tool_canvas(room: Canvas) -> None:
    """Tool: a spiral that turns out of a dark eye."""
    s = room.layer()
    frame(s, 293, 13, 47, 50)
    for y in range(14, 62):
        for x in range(294, 339):
            s.dot(x, y, spiral(x - 316, (y - 36) * 1.05))
    s.text(323, 56, "TOOL", CENTER)
    s.rect(306, 10, 20, 1, CHROME)
    room.led(s, 307, 11, 18, 1)


def spiral(dx: float, dy: float) -> str:
    """The color of the spiral at a distance from its center."""
    away = math.hypot(dx, dy)
    if away > 22.5:
        return VOID
    if away < 4:
        return CENTER if away < 2 else PUPIL
    return ramp((away / 5.2 - math.atan2(dy, dx) / math.tau * 2) % 2, SPIRAL, VOID)
