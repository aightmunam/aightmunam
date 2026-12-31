"""The lamps and candles."""

import math
import random

from .brushes import dome, pole
from .canvas import Canvas
from .colors import CARAMEL, CHROME, FLAME, GLINT, INK, STEEL, WHITE, WOOD_DARK, mix, ramp
from .pixels import DECK_CEILING
from .plan import GLOBES, MOON_LAMP, PAPER_LAMP, READING_LAMP, WALL_LIGHTS

ASH_LIGHT, ASH = "#e6cfa3", "#b8955f"
SHADE_LIGHT, SHADE = "#2f6b4f", "#1f4a38"  # Green enamel.
PLATE = "#1a1210"  # Dark wood under the small lights.
GLOBE_LIT = (0.35, "#fff0c4"), (0.62, "#ffd489"), (0.88, "#f5a24e")  # From the middle out.
GLOBE_OFF = (0.3, CHROME), (0.46, "#dfe5ea"), (0.58, "#4a525d"), (0.8, "#8a705c")  # Top down.
MOON_LIT = (4, "#fff4d8"), (6.3, "#ffe3ae")
PAPER_LIT = (2, "#fff0cf"), (4, "#ffdca4")
SALT = (
    "...ll....",
    "..llol...",
    "..looll..",
    ".llooool.",
    ".looyool.",
    ".loyyyool",
    "looyyyool",
    "looyyoool",
    ".ooooool.",
)
SALT_LIT = {"l": "#ffb48a", "o": "#ff8248", "y": "#ffd9a0"}
SALT_OFF = {"l": "#f0b096", "o": "#e08f6e", "y": "#eba888"}


def globes(room: Canvas) -> None:
    """Three glass globes on long cords."""
    s = room.layer()
    on = room.scene.lamps_on
    for x, y, r in GLOBES:
        s.rect(x, DECK_CEILING, 1, y - DECK_CEILING - r, "#5a616b")
        for j in range(-r, r + 1):
            for i in range(-r, r + 1):
                if i * i + j * j <= r * r + 1:
                    if on:
                        color = ramp(math.hypot(i, j) / r, GLOBE_LIT, "#b8642c")
                    else:
                        color = mix(ramp((j + r) / (2 * r), GLOBE_OFF, "#c9a98b"), "#d98a4a", 0.45)
                    s.dot(x + i, y + j, color, glow=on)
        s.rect(x - r // 2, y - r // 2 - 1, 2, 2, WHITE, glow=True)
        if room.scene.awake:
            room.led(s, x - 1, y + r, 3, 1)


def arc_lamp(room: Canvas) -> None:
    """Chrome arc lamp over the sofa, on a marble foot."""
    s = room.layer()
    s.rect(211, 184, 9, 6, "#f7f4ef")
    for q in range(172):
        angle = math.radians(180 - q)
        x, y = round(238 + math.cos(angle) * 21), round(140 - math.sin(angle) * 24)
        s.dot(x, y, GLINT)
        s.dot(x, y + 1, STEEL)
    s.rect(217, 140, 1, 45, GLINT)
    s.rect(218, 140, 1, 45, STEEL)
    dome(s, 258, 137, (2, 4, 6, 7, 7, 7))
    room.led(s, 252, 143, 13, 1)


def reading_lamp(room: Canvas) -> None:
    """A pale wooden lamp with a green shade that leans over the Barcelona chair."""
    s = room.layer()
    x, y = READING_LAMP
    s.rect(x + 7, y - 6, 1, 28, ASH_LIGHT)
    s.rect(x + 8, y - 6, 1, 28, ASH)
    s.rect(x + 4, y + 22, 8, 1, ASH_LIGHT)
    s.rect(x + 4, y + 23, 8, 1, ASH)
    s.rect(x, y - 5, 7, 1, ASH)
    for row, half in enumerate((1, 2, 3, 4)):
        s.rect(x - half, y - 4 + row, 2 * half + 1, 1, SHADE_LIGHT)
        s.rect(x + 1, y - 4 + row, half, 1, SHADE)
    room.led(s, x - 3, y, 7, 1)
    room.cast(s)


def small_lamps(room: Canvas) -> None:
    """The wall lights, the salt lamp on the amp and the moon lamp on the floor."""
    s = room.layer()
    for x in WALL_LIGHTS:
        pole(s, x, 117, 8)
        room.led(s, x, 116, 3, 1)
        room.led(s, x, 125, 3, 1)
    night = room.scene.dark
    s.rect(129, 163, 9, 1, WOOD_DARK)
    s.art(129, 154, SALT, SALT_LIT if night else SALT_OFF, glow=night)
    moon_lamp(room)


def moon_lamp(room: Canvas) -> None:
    """A moon with craters."""
    night = room.scene.dark
    s = room.layer(glow=night)
    cx, cy = MOON_LAMP
    s.rect(cx - 4, cy + 7, 9, 1, PLATE, glow=False)
    chance = random.Random(3)
    craters = [
        (chance.uniform(-5, 5), chance.uniform(-5, 5), chance.uniform(1, 2.2)) for _ in range(7)
    ]
    for j in range(-7, 8):
        for i in range(-7, 8):
            away = math.hypot(i, j)
            if away >= 7.4:
                continue
            if night:
                color = ramp(away, MOON_LIT, "#f0bd7c")
            else:
                color = "#f1eadc" if away < 6 else "#d3c8b4"
            if any(math.hypot(i - x, j - y) < r for x, y, r in craters):
                color = mix(color, CARAMEL if night else "#b3a892", 0.32)
            s.dot(cx + i, cy + j, color)


def paper_lamp(room: Canvas) -> None:
    """Tall paper lamp in front of the linen."""
    on = room.scene.lamps_on
    s = room.layer(glow=on)
    for x in range(PAPER_LAMP - 4, PAPER_LAMP + 5):
        away = abs(x - PAPER_LAMP)
        if on:
            paper, rib = ramp(away, PAPER_LIT, "#f2b56c"), "#a8682f"
        else:
            paper, rib = "#f7f1e4" if away < 3 else "#ddd2bf", "#a99c86"
        s.rect(x, 132, 1, 41, paper)
        for y in range(132, 173, 6):
            s.dot(x, y, mix(paper, rib, 0.38))
    for x in (PAPER_LAMP - 3, PAPER_LAMP + 3):
        s.rect(x, 173, 1, 8, INK, glow=False)


def candles(room: Canvas) -> None:
    """Three candles on the floor by the stair."""
    s = room.layer()
    for x, y, h in ((187, 195, 6), (191, 193, 9), (195, 196, 4)):
        s.rect(x, y, 3, h, "#f3e2c4")
        s.rect(x + 2, y, 1, h, "#d3b88e")
        s.rect(x, y + h, 3, 1, PLATE)
        s.dot(x + 1, y - 1, INK)
    if room.scene.lamps_on:
        for n, f in enumerate(room.flip(0.7, glow=True)):
            for k, (x, y) in enumerate(((188, 195), (192, 193), (196, 196))):
                h = 2 + (k + n) % 2
                f.rect(x, y - 1 - h, 1, h, FLAME)
                f.dot(x, y - 2, "#fff3c4")
