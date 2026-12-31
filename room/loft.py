"""The loft itself: walls, floors, window frames, rugs, rail and stair."""

import math

from .brushes import pole
from .canvas import Canvas
from .city import Sky, sky, sky_at
from .colors import CHROME, GLINT, GRAPHITE, HALO, IRON, NAVY, PLANKS, STEEL, WARM, WHITE, mix, ramp
from .layer import Layer
from .pixels import (
    DECK_CEILING,
    DECK_END,
    DECK_FLOOR,
    GLASS_LEFT,
    GLASS_RIGHT,
    LOFT_CEILING,
    LOFT_FLOOR,
    H,
    Shape,
    W,
    path,
)
from .scene import Phase, Scene

WALL, CEILING = "#e6ded3", "#f3ede4"
OAK, JOINT = ("#3b2c26", "#33251f", "#45342c"), "#211713"
LINEN_FOLDS = "#e9e1d5", "#f7f2e9", "#ded4c6", "#cfc4b4"
WALL_LEFT = 44  # The planked wall of the upper floor ends here.
RIGHT_CORNER = 342  # The back wall meets the right wall here.
FINS = 44, 78, 113, 148, DECK_END, 218, 252, GLASS_RIGHT - 1

# One plain color under each surface, so that scaling leaves no seams of sky.
BACKING: tuple[Shape, ...] = (
    (0, 0, W, DECK_CEILING, CEILING),
    (0, DECK_CEILING, WALL_LEFT, 76, PLANKS[1]),
    (0, DECK_FLOOR, DECK_END, 12, "#4a3327"),
    (0, 96, DECK_END, 82, "#d2c7b8"),
    (0, LOFT_FLOOR, W, H - LOFT_FLOOR, OAK[0]),
    (270, DECK_CEILING, 16, 170, LINEN_FOLDS[0]),
    (GLASS_RIGHT, DECK_CEILING, W - GLASS_RIGHT, 106, WALL),
    (GLASS_RIGHT, 114, W - GLASS_RIGHT, 64, PLANKS[1]),
)


def shell(room: Canvas) -> None:
    """Walls, floors and window frames of the open two-storey loft."""
    scene = room.scene
    if scene.lamps_on:  # Lamps mirrored in the panes.
        mirrored = room.layer(style="opacity:.28", glow=True)
        for x in range(188, 284, 2):
            mirrored.rect(x, 171 + x % 3, 1, 3, WARM)
    room.layer().raw = "".join(
        path([(x, y, w, h, room.lighting.shade(x + w // 2, y + h // 2, color))])
        for x, y, w, h, color in BACKING
    )
    s = room.layer()
    s.shell = True
    colors = sky(scene)
    for y in range(H):
        for x in range(W):
            if not is_glass(x, y):
                color, room.depth[x, y] = surface(x, y, scene, colors)
                s.dot(x, y, color)
    if scene.phase is Phase.DAY and scene.clear:
        sunlight(s)
    window_frames(s)
    glints(s, colors)
    room.led(s, DECK_END - 1, 97, 1, 3)
    room.led(s, 12, 101, 170, 1)
    room.led(s, 12, DECK_CEILING, 170, 1)
    room.led(s, GLASS_RIGHT + 2, DECK_CEILING, 54, 1)
    bokhara(s)
    wool_rugs(s)


def is_glass(x: int, y: int) -> bool:
    """Tell if a pixel shows the city."""
    upstairs = x >= WALL_LEFT and DECK_CEILING <= y < DECK_FLOOR
    hall = x >= DECK_END and DECK_CEILING <= y < LOFT_FLOOR
    return GLASS_LEFT <= x < GLASS_RIGHT and (upstairs or hall)


def surface(x: int, y: int, scene: Scene, colors: Sky) -> tuple[str, float]:
    """The color of a wall or floor pixel, and the share of the light that gets there."""
    if x < DECK_END and y < 101:
        return deck_surface(x, y)
    left, right = (GLASS_LEFT - x) / GLASS_LEFT, (x - RIGHT_CORNER) / 10
    near = (y - LOFT_FLOOR) / (H - LOFT_FLOOR)
    if near >= max(left, right, 0):
        return hall_floor(x, near, scene, colors), 1 - 0.05 * near
    if x < DECK_END and y < LOFT_CEILING:
        return "#efe8dd", 0.78
    if x >= DECK_END and y < DECK_CEILING:
        return CEILING, 0.9
    if left > 0 or right > 0:
        return WALL, 0.8 if left > 0 else 0.88
    return back_wall(x, y), 1


def deck_surface(x: int, y: int) -> tuple[str, float]:
    """The upper floor, its edge and the wall behind the bed."""
    if y >= 96:
        return ("#f1ebe1" if y < 100 else "#8f8578"), 1
    if y >= DECK_FLOOR:
        return deck_oak(x, (y - DECK_FLOOR) / 12), 1
    if y < DECK_CEILING:
        return CEILING, 0.9
    return PLANKS[x % 4], 0.8 if x < GLASS_LEFT else 1


def back_wall(x: int, y: int) -> str:
    """The lower back wall: veined marble in the kitchen, then plaster, then planks."""
    if x >= GLASS_RIGHT:
        return WALL if y < 114 else PLANKS[x % 4]
    if x >= 90:
        return "#cfc4b6"
    vein = abs(math.sin((x * 1.1 + y * 0.8) * 0.16 + math.sin(y * 0.21 + x * 0.07) * 1.9))
    return ramp(vein, ((0.07, "#b9b2ab"), (0.2, "#d6d0c9")), "#ebe7e1")


def hall_floor(x: int, near: float, scene: Scene, colors: Sky) -> str:
    """The polished floor. In front of the glass it mirrors the sky."""
    color = chevrons(x, near)
    if not DECK_END <= x < GLASS_RIGHT + near * 16:
        return color
    mirrored = colors[3]
    if scene.dark and (x // 5) % 3 == 0:
        mirrored = mix(mirrored, HALO, 0.25)
    return mix(color, mirrored, (0.5 if scene.dark else 0.34) * (1 - near) ** 1.3)


def chevrons(x: int, near: float) -> str:
    """Smoked oak, laid in chevrons. `near` is 0 at the back wall and 1 at the front."""
    across = (x + 0.5 - 196) / (1 + near * 0.42) + 406
    band, q = int(across // 12), across % 12
    along = near * (1.25 + near * 0.45) * 26
    plank = (along + (q if band % 2 else 12 - q) * 0.62) / 4.6
    if q < 1 or plank % 1 < 0.17:
        return JOINT
    return OAK[(int(plank) * 7 + band * 3) % 3]


def deck_oak(x: int, near: float) -> str:
    """The boards of the upper floor."""
    across = int((x - 196) / (1 + near * 0.12) + 400)
    return "#2e1f18" if across % 9 == 0 else ("#553b2d", "#4a3327", "#5f4333")[across // 9 % 3]


def sunlight(s: Layer) -> None:
    """The sun through the glass, on the floor."""
    for y in range(180, 214):
        for start in (196, 230, 262):
            left = start + (y - 180) // 2
            for x in range(left, left + 24):
                s.dot(x, y, mix(s.cells[x, y][0], "#ffdca0", 0.34))


def window_frames(s: Layer) -> None:
    """Slim fins, one rail and the floor track."""
    for x in FINS:
        bottom = DECK_FLOOR if x < DECK_END else LOFT_FLOOR
        s.rect(x, DECK_CEILING, 1, bottom - DECK_CEILING, GRAPHITE)
        s.rect(x + 1, DECK_CEILING, 1, bottom - DECK_CEILING, CHROME)
    s.rect(DECK_END, 108, GLASS_RIGHT - DECK_END, 1, GRAPHITE)
    s.rect(DECK_END, 109, GLASS_RIGHT - DECK_END, 1, CHROME)
    s.rect(GLASS_LEFT, DECK_FLOOR, DECK_END - GLASS_LEFT, 1, "#8f7358")
    s.rect(DECK_END, LOFT_FLOOR - 1, GLASS_RIGHT - DECK_END, 1, GRAPHITE)


def glints(s: Layer, colors: Sky) -> None:
    """Reflections that cross the big panes."""
    for left, bottom, length in (
        (206, 96, 26),
        (210, 96, 20),
        (242, 84, 18),
        (62, 44, 16),
        (100, 30, 12),
    ):
        for q in range(length):
            x, y = left + q // 2, bottom - q
            if is_glass(x, y):
                s.dot(x, y, mix(sky_at(colors, y), WHITE, 0.3), glow=True)


def curtain(room: Canvas) -> None:
    """Floor-length linen at the right end of the glass."""
    s = room.layer()
    for x in range(270, GLASS_RIGHT):
        height = LOFT_FLOOR - DECK_CEILING + (x % 4 == 1)
        s.rect(x, DECK_CEILING, 1, height, LINEN_FOLDS[x % 4])
    s.rect(DECK_END, DECK_CEILING, GLASS_RIGHT - DECK_END, 1, STEEL)


MADDER, MADDER_DARK, KNOT = "#8a2a33", "#4f1720", "#ecdcc0"


def bokhara(s: Layer) -> None:
    """A hand-knotted Bokhara from Lahore, wider at the front."""
    for y in range(188, 214):
        near = (y - 188) / 25
        spread = round(near * 13)
        left, right = 204 - spread, 296 + spread
        for x in range(left, right):
            u = (x + 0.5 - 250) / (1 + near * 0.28)
            s.dot(x, y, knot(x, y, min(x - left, right - 1 - x), u))


def knot(x: int, y: int, edge: int, u: float) -> str:
    """One knot of the Bokhara: fringe, borders, then rows of guls on madder red."""
    v = y - 188
    end = min(v, 25 - v)
    if end == 0:
        return KNOT if x % 2 else MADDER
    if edge < 2 or end < 2:
        return MADDER_DARK
    if edge in (3, 4) or end == 2:
        return KNOT if (x + y) % 3 else MADDER
    if edge < 6 or end == 3:
        return MADDER_DARK
    return gul((u + 300) % 14 - 7, (v - 4) % 9 - 4)


def gul(across: float, along: int) -> str:
    """One stitch of a gul, the eight-sided flower of a Bokhara, from its middle."""
    away = abs(across) / 5.4 + abs(along) / 3.9
    if away <= 0.3:
        return NAVY
    if away <= 0.74:
        return "#d98a5b" if across * along > 0 else MADDER_DARK
    return KNOT if away < 1 else MADDER


def wool_rugs(s: Layer) -> None:
    """A round rug at the reading chair, and a small one at the bed."""
    for y in range(197, 213):
        half = round(27 * math.sqrt(max(0, 1 - ((y - 204.5) / 8.2) ** 2)))
        for x in range(164 - half, 164 + half):
            check = ("#f3ece0", "#e6dccb")[(x // 5 + y // 3) % 2]
            s.dot(x, y, check if half - abs(x - 164) > 2 else "#d3c5af")
    for y in range(89, 95):
        s.rect(66 - (y - 89), y, 30, 1, "#efe7da" if y % 2 else "#e2d6c4")


def rail(room: Canvas) -> None:
    """The glass rail of the upper floor."""
    s = room.layer()
    s.rect(12, 78, DECK_END - 12, 1, CHROME)
    s.rect(12, 79, DECK_END - 12, 1, IRON)
    for x in (12, 55, 98, 141, DECK_END - 1):
        s.rect(x, 79, 1, 19, CHROME)
    for x in (30, 74, 150):
        for q in range(9):
            s.dot(x + q, 95 - q, "#8d93a5" if room.scene.dark else WHITE)


POLE, TREADS, TURN = 198, 19, 32  # Middle of the stair, number of treads, degrees per tread.
STAIR_RX, STAIR_RY = 13, 3.6


def stair(room: Canvas) -> None:
    """Chrome spiral stair: a pole with treads that turn round it."""
    s = room.layer()
    behind = [k for k in range(TREADS) if math.sin(math.radians(k * TURN + 56)) < 0]
    handrail(s, front=False)
    for k in behind:
        tread(room, s, k)
    pole(s, POLE - 1, 80, 110)
    for k in range(TREADS):
        if k not in behind:
            tread(room, s, k)
    handrail(s, front=True)
    s.disc(POLE, 190, 7, 1.6, STEEL)
    room.cast(s)


def tread(room: Canvas, s: Layer, k: int) -> None:
    """One step, with a light under its front edge."""
    start = math.radians(k * TURN + 40)
    wood = "#d2a87e" if math.sin(start + 0.3) > -0.2 else "#a87d58"
    for j in range(-4, 5):
        for i in range(-STAIR_RX, STAIR_RX + 1):
            turn = (math.atan2(j / STAIR_RY, i / STAIR_RX) - start + 0.05) % math.tau
            if math.hypot(i / STAIR_RX, j / STAIR_RY) <= 1 and turn < math.radians(40):
                x, y = POLE + i, 187 - k * 5 + j
                lit = room.scene.lamps_on and j > 0
                s.dot(x, y, wood)
                s.dot(x, y + 1, CHROME)
                s.dot(x, y + 2, "#ffbe72" if lit else IRON, glow=lit)


def handrail(s: Layer, *, front: bool) -> None:
    """The half of the handrail in front of the pole, or the half behind it."""
    top, under, post = (CHROME, STEEL, GLINT) if front else (STEEL, IRON, STEEL)
    for q in range((TREADS - 1) * TURN):
        angle = math.radians(q + 56)
        if (math.sin(angle) >= 0) == front:
            x = round(POLE + math.cos(angle) * STAIR_RX)
            y = round(187 - q / TURN * 5 + math.sin(angle) * STAIR_RY) - 13
            s.dot(x, y, top)
            s.dot(x, y + 1, under)
            if q % TURN == 0:
                s.rect(x, y + 1, 1, 12, post)
