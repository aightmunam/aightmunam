"""The bed, and the desk with the PC."""

import math
import textwrap
from collections.abc import Iterator
from datetime import datetime
from itertools import cycle, islice

from .brushes import legs, pole
from .canvas import Canvas
from .colors import (
    BURGUNDY,
    CHROME,
    CORAL,
    GLINT,
    GOLD,
    IVORY,
    LEATHER,
    SCREEN_RED,
    SHEET,
    SOOT,
    STEEL,
    TEAL,
    WHITE,
    WOOD_DARK,
    WOOD_LIGHT,
    mix,
)
from .layer import Layer
from .live import Commit
from .motion import Motion
from .pixels import SCALE, Box, fill, glyph
from .scene import Activity

LINEN_BASE, LINEN_EDGE = "#b9a88f", "#d3c5af"
STAND, CASE, SCREEN = "#2a2a31", "#17171c", "#10151f"
RGB = "#35d0ff", "#b06bff", "#ff5fa2"  # The lights of the PC and the desk.
PC_WHITE, PC_EDGE, FAN_OFF = "#eceaf2", "#b9b6c6", "#55516a"
FAN = (".oooo.", "o....o", "o.oo.o", "o.oo.o", "o....o", ".oooo.")
AERON = (  # The mesh back, the pad for the lower back, the arms and the seat.
    "...ffffffffffff...",
    "..ffm.m.mm.m.mff..",
    ".ffm.m.m..m.m.mff.",
    ".fm.m.m.mm.m.m.mf.",
    ".ff.m.m.mm.m.m.ff.",
    "..fm.m.m..m.m.mf..",
    "..ff.m.m..m.m.ff..",
    "..ffm.m.ss.m.mff..",
    "...fm.m.ss.m.mf...",
    "aa.ff.ppsspp.ff.aa",
    "aa.ffpppsspppff.aa",
    ".a..fpppsspppf..a.",
    ".a..ff.pssp.ff..a.",
    ".a...ffffffff...a.",
    ".aa...ffssff...aa.",
    "..aaffffffffffaa..",
    "..ffffffffffffff..",
    "...eeeeeeeeeeee...",
    ".....eeeeeeee.....",
    ".......ssss.......",
)
CUP = ("ooo.", "cccc", "ccc.")
CUPS = (111, IVORY), (145, CORAL), (107, TEAL), (115, GOLD), (141, IVORY)  # In order of use.
PER_CUP = 6  # Things done on GitHub.
GUN, BLOOD = "#2d3036", "#8f2020"

REPO_COLOR, MESSAGE_COLOR = "#7ee0a1", "#dbe4f0"
MONITOR: Box = (108, 46, 42, 25)
COLUMNS, ROW, BLOCK = 20, 12, 44  # Characters in a line, then SVG units per line and per commit.
HOLD = 4  # Seconds that each commit stays on the screen.


def bed(room: Canvas) -> None:
    """The bed, made when I am out of it, and its lamp."""
    scene = room.scene
    s = room.layer()
    s.rect(1, 74, 5, 28, LINEN_BASE)
    s.rect(1, 74, 5, 1, LINEN_EDGE)
    for y in range(78, 100, 5):
        s.rect(2, y, 4, 1, "#9d8c74")
    s.rect(6, 88, 51, 8, "#f4efe6")
    s.rect(4, 96, 55, 4, LINEN_BASE)
    s.rect(4, 96, 55, 1, LINEN_EDGE)
    legs(s, (8, 52), 100, 4)
    s.rect(7, 82, 14, 7, "#fdfaf4")
    s.rect(7, 88, 14, 1, "#d9cfc0")
    if scene.doing not in {Activity.SLEEP, Activity.READ}:
        s.rect(23, 86, 33, 10, BURGUNDY)
        s.rect(23, 86, 4, 10, SHEET)
        s.rect(27, 91, 29, 1, "#66242f")
        s.rect(17, 83, 6, 6, LEATHER)
    s.rect(12, 70, 1, 5, CHROME)
    s.disc(9, 69, 3, 2, "#ffe9c4" if scene.lamps_on else "#f3ebdc", glow=scene.lamps_on)


def desk(room: Canvas) -> None:
    """The desk and the gaming PC. The screen shows a game, or else my commits."""
    s = room.layer()
    s.rect(106, 76, 57, 3, WOOD_LIGHT)
    s.rect(106, 78, 57, 1, WOOD_DARK)
    for x in (110, 155):
        pole(s, x, 79, 25)
    s.rect(129, 71, 4, 5, STAND)
    s.rect(125, 75, 12, 1, STAND)
    s.rect(107, 45, 44, 27, "#1c1c22")
    s.rect(119, 74, 22, 2, CASE)
    tower(room, s)
    cups(room, s)
    for x, y, w in ((108, 71, 42), (120, 74, 20), (107, 79, 55)):  # Screen, keyboard and desk.
        light_strip(room, x, y, w)
    if room.scene.doing is Activity.PC:
        screen_shooter(room)
    else:
        screen_commits(room)


def tower(room: Canvas, s: Layer) -> None:
    """The white PC. Behind its glass side, a graphics card sits between two fans."""
    awake = room.scene.awake
    _, violet, pink = RGB if awake else (FAN_OFF,) * 3
    s.rect(153, 50, 10, 26, PC_WHITE)
    s.rect(153, 75, 10, 1, PC_EDGE)
    s.rect(154, 52, 8, 22, "#2b2838")
    s.rect(154, 61, 7, 3, PC_WHITE)
    s.rect(154, 64, 7, 1, pink, glow=awake)
    for n, (y, color) in enumerate(((54, pink), (67, violet))):
        fan = room.layer(Motion.TWINKLE, delay=n * 1.2, glow=True) if awake else s
        fan.art(155, y, FAN, {"o": color})


def cups(room: Canvas, s: Layer) -> None:
    """The coffee that today's work took. The count starts again each day, while I sleep."""
    weeks = room.scene.live.weeks
    today = weeks[-1][-1].done if weeks else 0
    for x, color in CUPS[: math.ceil(today / PER_CUP)]:
        s.art(x, 73, CUP, {"c": color, "o": "#3b2116"})


def light_strip(room: Canvas, x: int, y: int, w: int) -> None:
    """A strip of colored lights that runs like a wave while I am up."""
    if not room.scene.awake:
        return
    for n, color in enumerate(RGB):
        room.layer(glow=True).art(x, y, (stripes(n, w),), {"o": mix(CASE, color, 0.5)})
        lit = room.layer(Motion.TWINKLE, delay=n * 1.3, glow=True)
        lit.art(x, y, (stripes(n, w),), {"o": color})


def stripes(n: int, w: int) -> str:
    """The pixels of a strip that have color number `n`."""
    return "".join("o" if i // 4 % len(RGB) == n else "." for i in range(w))


def chair(room: Canvas) -> None:
    """The Herman Miller Aeron, from behind. The shirt shows through its mesh."""
    s = room.layer()
    s.art(
        122,
        77,
        AERON,
        {
            "f": "#3a3b45",
            "m": "#5c5d6a",
            "p": "#878894",
            "s": STEEL,
            "a": "#4a4b56",
            "e": "#5c5d6a",
        },
    )
    s.rect(130, 97, 1, 5, GLINT)
    s.rect(131, 97, 1, 5, STEEL)
    s.art(
        122, 101, ("......ssssss......", "..ssss..ss..ssss..", "ss......ss......ss"), {"s": STEEL}
    )
    legs(s, (122, 130, 138), 104, 1, color=SOOT)


def screen_commits(room: Canvas) -> None:
    """My newest commits, in half-size pixels, one after the other."""
    room.layer(glow=True).rect(*MONITOR, SCREEN)
    commits = room.scene.live.commits
    if not commits:
        return
    log = room.layer(Motion.LOG)
    log.clip = "monitor"
    log.raw = scroll(len(commits)) + fill(
        (color, small_text(line, n * BLOCK + row * ROW))
        for n, commit in enumerate(on_screen(commits))
        for row, (color, line) in enumerate(entry(commit, room.scene.now))
    )


def on_screen(commits: tuple[Commit, ...]) -> tuple[Commit, ...]:
    """The commits, then the three that fit on the screen again, so that the loop has no jump."""
    return (*commits, *islice(cycle(commits), 3))


def entry(commit: Commit, now: datetime) -> Iterator[tuple[str, str]]:
    """The lines of one commit: its repo and age, then its message."""
    hours = max(0, int((now - commit.when).total_seconds() // 3600))
    age = f"{hours // 24}D" if hours >= 24 else f"{hours}H"
    room_left = COLUMNS - len(age)
    yield REPO_COLOR, commit.repo.upper()[: room_left - 1].ljust(room_left) + age
    message = commit.message.upper()
    for line in textwrap.wrap(message, COLUMNS, max_lines=2, placeholder=".."):
        yield MESSAGE_COLOR, line


def small_text(line: str, top: int) -> str:
    """Path data for one line of the screen, `top` SVG units down."""
    left, top = (MONITOR[0] + 1) * SCALE, (MONITOR[1] + 1) * SCALE + top
    return "".join(
        f"M{left + column * 8 + i * 2} {top + j * 2}h2v2h-2z"
        for column, char in enumerate(line)
        for i, j in glyph(char)
    )


def scroll(count: int) -> str:
    """The style that holds each commit for a while, then steps to the next."""
    stops = "".join(
        f"{n * 100 / count:.1f}%,{(n + 0.92) * 100 / count:.1f}%"
        f"{{transform:translateY(-{n * BLOCK}px)}}"
        for n in range(count)
    )
    return (
        f"<style>@keyframes log{{{stops}100%{{transform:translateY(-{count * BLOCK}px)}}}}"
        f".log{{animation:log {count * HOLD}s infinite}}</style>"
    )


def screen_shooter(room: Canvas) -> None:
    """A shooter in the desert."""
    s = room.layer(glow=True)
    left, top, wide, high = MONITOR
    s.rect(left, top, wide, 14, "#e0a165")
    s.rect(left, top + 14, wide, high - 14, "#7a5a45")
    for x, y, w in ((109, 52, 9), (139, 50, 11), (122, 56, 6)):
        s.rect(x, y, w, 60 - y, "#a86f4b")
    s.rect(141, 65, 9, 6, GUN)
    s.rect(138, 64, 6, 2, GUN)
    s.rect(110, 68, 10, 1, SCREEN_RED)
    a, b = room.flip(1.4, glow=True)
    a.rect(133, 57, 2, 4, BLOOD)
    b.rect(122, 58, 2, 4, BLOOD)
    b.rect(136, 63, 2, 2, "#fff0a0")
    s = room.layer(glow=True)
    for x, y in ((131, 56), (131, 60), (129, 58), (133, 58)):
        s.dot(x, y, WHITE)
