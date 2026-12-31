"""The plants."""

import math
import random
from collections.abc import Sequence

from .canvas import Canvas
from .colors import CORAL, GOLD, LEAF, ORANGE, chrome, mix
from .layer import Layer

STEM, SOIL, CORD = "#35522f", "#3a2f28", "#8d7a64"
CLAY_LIGHT, CLAY, CLAY_DARK, CLAY_EDGE = "#d98a5a", "#b8643c", "#9a4f2e", "#7e3f26"
CERAMIC = tuple(mix("#e9e1d5", "#8f8578", abs(q - 4) / 9) for q in range(12))
TERRACOTTA_POT = tuple(mix(CLAY_LIGHT, "#7a3f26", q / 12) for q in range(12))
TAG = "#f4efe2"
FULL_GROWN = 30  # Days in a row until it flowers.
WILTED = 7  # Idle days until only a sprout is left.
CHROME_POT = tuple(chrome(q / 14) for q in range(14))


def pot(
    s: Layer, x: int, y: int, h: int, colors: Sequence[str], corner: tuple[int, int] = (1, 1)
) -> None:
    """A pot with one color per column. `corner` is cut off at each side of its foot."""
    w = len(colors)
    for q, color in enumerate(colors):
        s.rect(x + q, y, 1, h - corner[1] * (min(q, w - 1 - q) < corner[0]), color)
    s.rect(x, y, w, 1, SOIL)


def hanging_plant(room: Canvas, x: int, top: int, drop: int, vines: Sequence[int]) -> None:
    """Pothos in a clay pot on cords, with one vine per length in `vines`."""
    s = room.layer()
    y = top + drop
    for q in range(drop):
        spread = round(4 * q / drop)
        s.dot(x - spread, top + q, CORD)
        s.dot(x + spread, top + q, CORD)
    s.rect(x - 5, y, 11, 1, CLAY_LIGHT)
    s.rect(x - 5, y + 1, 11, 3, CLAY)
    s.rect(x - 4, y + 4, 9, 1, CLAY_DARK)
    s.rect(x - 3, y + 5, 7, 1, CLAY_EDGE)
    for q in range(-5, 6):
        crown = (abs(q) < 4) + (abs(q) < 3)
        s.rect(x + q, y - 1 - crown, 1, 2 + (abs(q) < 4), LEAF[(q * 3) % 4])
    chance = random.Random(x)
    for n, (side, length) in enumerate(zip((-7, -6, -5, 5, 6, 7), vines, strict=True)):
        vine(s, chance, x + side, y, length, n)


def vine(s: Layer, chance: random.Random, x: int, y: int, length: int, n: int) -> None:
    """Vine number `n`, with a leaf on every third pixel."""
    outward = -1 if n < 3 else 1
    for j in range(length):
        stem = x + round(math.sin(j * 0.55 + n) * 0.8)
        s.dot(stem, y + j, LEAF[0])
        if j % 3 == n % 3:
            side = outward if j <= 6 else 1 if j // 3 % 2 else -1
            s.rect(min(stem, stem + side), y + j, 2, 2, chance.choice(LEAF[1:]))
            s.dot(stem + side, y + j, LEAF[3])


def window_pothos(room: Canvas) -> None:
    """The big one at the upper window."""
    hanging_plant(room, 64, 8, 16, (17, 10, 22, 13, 18, 9))


def kitchen_pothos(room: Canvas) -> None:
    """The one over the kitchen."""
    hanging_plant(room, 82, 101, 9, (11, 17, 8, 14, 19, 10))


def monstera(room: Canvas) -> None:
    """A monstera with slit leaves."""
    s = room.layer()
    x, y = 110, 201
    for tip_x, tip_y in ((102, 186), (108, 180), (117, 184), (99, 193), (121, 192)):
        for q in range(13):
            along = q / 12
            s.dot(round(x + (tip_x - x) * along), round(y + (tip_y - y) * along), STEM)
    for cx, cy, rx, ry, tone in (
        (99, 193, 5, 3.4, 1),
        (121, 192, 5, 3.4, 0),
        (102, 186, 5.4, 4.2, 2),
        (117, 184, 5.4, 4.2, 1),
        (108, 179, 5.6, 4.6, 3),
    ):
        s.disc(cx, cy, rx, ry, LEAF[tone])
        s.rect(cx, round(cy - ry) + 1, 1, round(ry * 2) - 1, LEAF[max(0, tone - 1)])
        for row in (cy - 2, cy + 1):  # The slits in the edge of the leaf.
            for reach in (rx - 0.4, rx - 1.4):
                s.cells.pop((round(cx - reach), row), None)
                s.cells.pop((round(cx + reach), row), None)
    pot(s, x - 6, 201, 9, CERAMIC, (2, 1))
    s.rect(x - 6, 204, 12, 1, ORANGE)
    room.cast(s)


def snake_plant(room: Canvas) -> None:
    """A snake plant in a clay pot."""
    s = room.layer()
    x, y = 338, 190
    for dx, h, lean in ((-4, 15, -2), (-2, 22, -1), (0, 27, 0), (2, 20, 1), (4, 13, 2)):
        for q in range(h):
            left = x + dx + round(lean * q / h)
            band = q % 4 == 0
            s.rect(left, y - q, 2 if q < h - 3 else 1, 1, STEM if band else LEAF[1])
            s.dot(left, y - q, "#8f9a4e" if band else "#c9b45a")
    pot(s, x - 5, y, 10, TERRACOTTA_POT)
    room.cast(s)


def streak_plant(room: Canvas) -> None:
    """The plant on the kitchen island: a leaf for each day in a row on GitHub.

    Its pot counts the days. It flowers after 30 days, and hangs its head when I stop.
    """
    days, idle = room.scene.live.streak
    if idle >= WILTED:
        days = 0
    s = room.layer()
    x, y = 34, 164
    grown = min(days, FULL_GROWN)
    height = 3 + grown * 2 // 3
    tones = ("#8a7f45", "#a39a55") if idle else (LEAF[1], LEAF[3])
    stem = [(x, y - q) for q in range(height)]
    if idle:  # The top third bends over.
        bend = height // 3
        stem = stem[: height - bend] + [
            (x + q + 1, y - height + bend + 1 + q * q // 5) for q in range(bend)
        ]
    for spot in stem:
        s.dot(*spot, STEM)
    for n in range(max(grown, 2)):
        at_x, at_y = stem[min(len(stem) - 1, 2 + n * (height - 2) // max(grown, 2))]
        side, reach = (-1 if n % 2 else 1), 2 + (n * 7 % 3) + (grown > 12 and n < grown * 2 // 3)
        for q in range(1, reach + 1):
            s.dot(
                at_x + side * q,
                at_y - (0 if idle else q // 2) + (q // 2 if idle else 0),
                tones[n // 2 % 2],
            )
        s.dot(at_x + side * reach, at_y + (1 if idle else -reach // 2), tones[1])
    if days >= FULL_GROWN and not idle:
        for dx, dy in ((0, 0), (-4, 5), (4, 8), (-5, 12), (3, 3)):
            s.art(x + dx - 1, y - height + dy - 1, (".p.", "pyp", ".p."), {"p": CORAL, "y": GOLD})
    s.rect(x - 7, y, 15, 1, CLAY_LIGHT)
    s.rect(x - 6, y + 1, 13, 7, TAG)
    s.rect(x + 6, y + 1, 1, 7, CLAY_LIGHT)
    count = str(0 if idle else days)
    s.text(x + 1 - len(count) * 2, y + 2, count, CLAY_DARK)
    room.cast(s)


def olive_tree(room: Canvas) -> None:
    """An olive tree in a chrome pot."""
    s = room.layer()
    pot(s, 276, 180, 11, CHROME_POT, (2, 2))
    s.rect(282, 146, 1, 35, "#6b4a34")
    s.rect(284, 154, 1, 27, "#6b4a34")
    chance = random.Random(4)
    for _ in range(34):
        angle, away = chance.random() * math.tau, chance.random() ** 0.6
        x, y = 283 + math.cos(angle) * away * 12, 150 + math.sin(angle) * away * 18
        s.disc(x, y, 2.6, 1.5, chance.choice((LEAF[1], LEAF[2], LEAF[0], LEAF[3])))
    room.cast(s)
