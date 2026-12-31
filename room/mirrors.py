"""The mirrors, and what they show."""

import math

from .canvas import Canvas
from .city import sky
from .colors import GLINT, HALO, NEON, PLANKS, STEEL, WHITE, mix
from .plan import ROUND_MIRROR
from .scene import Scene

NEON_OFF = "#d9582c", "#f08a55", "#b8431f"  # The frame of the tall mirror by day.


def reflect(scene: Scene, u: float, v: float) -> str:
    """What a mirror shows: the city on one side and the warm room on the other."""
    warm = "#c9a585" if scene.lamps_on else "#4a4660" if scene.dark else "#efe6d8"
    if u < 0.42:
        color = mix(sky(scene)[min(4, int(v * 5))], warm, 0.25)
    else:
        color = mix(warm, PLANKS[1], 0.55 if v > 0.72 else 0.12 if int(u * 9) % 2 else 0.2)
    streak = (u * 1.1 + v) % 1
    return mix(color, WHITE, 0.5 if 0.52 < streak < 0.58 else 0.3 if 0.62 < streak < 0.65 else 0)


def round_mirror(room: Canvas) -> None:
    """A small mirror with a halo."""
    s = room.layer()
    (cx, cy), r = ROUND_MIRROR, 9
    if room.scene.lamps_on:
        s.disc(cx, cy, r + 2, r + 2, HALO, glow=True)
    s.disc(cx, cy, r + 1, r + 1, STEEL)
    s.disc(cx - 0.5, cy - 0.5, r + 0.6, r + 0.6, GLINT)
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if math.hypot(x - cx, y - cy) < r:
                s.dot(x, y, reflect(room.scene, (x - cx + r) / (2 * r), (y - cy + r) / (2 * r)))


def tall_mirror(room: Canvas) -> None:
    """A wavy mirror with a neon edge."""
    s = room.layer()
    on = room.scene.dark
    for y in range(40, 93):
        row, end = y - 40, min(y - 40, 92 - y)
        half = round(8.4 + 1.3 * math.sin(row * 0.62) - max(0, 4 - end))
        left, right = 83 - half, 83 + half
        for x in range(left, right + 1):
            edge = min(x - left, right - x)
            if edge >= 3 and end >= 3:
                s.dot(x, y, reflect(room.scene, (x - left) / (right - left), row / 52))
            elif on:
                s.dot(x, y, mix(NEON, WHITE, 0.55 if edge == 1 else 0.12), glow=True)
            else:
                s.dot(x, y, NEON_OFF[edge % 3])
    room.cast(s)
