"""Berlin behind the glass: sky, skyline, river, train and weather."""

import math
import random
from dataclasses import dataclass
from itertools import pairwise

from .canvas import Canvas
from .colors import AMBER, TERRACOTTA, WHITE, mix
from .layer import Layer
from .live import Weather, Week
from .motion import Motion
from .pixels import GLASS_LEFT, GLASS_RIGHT, LOFT_FLOOR, SCALE, H, W
from .scene import Party, Phase, Scene, Season, moon_age
from .trees import trees

type Sky = tuple[str, str, str, str, str]  # Top to bottom.

SUNSET: Sky = ("#5d7fb8", "#8d8dbb", "#d3969f", "#f0a878", "#f8c987")
SKY: dict[Phase, Sky] = {
    Phase.DAY: ("#5fa8dc", "#74b7e4", "#8cc6ea", "#a8d6ef", "#c5e5f3"),
    Phase.LOW_SUN: SUNSET,
    Phase.SUNSET: SUNSET,
    Phase.DUSK: ("#262a5c", "#3d3670", "#66457e", "#9c5879", "#cc7468"),
    Phase.NIGHT: ("#0c1230", "#10183b", "#152047", "#1b2953", "#22325e"),
}
GREY_DAY: Sky = ("#8b9aa8", "#96a5b2", "#a3b0bb", "#b1bcc5", "#c0c9cf")
STORM_DAY: Sky = ("#4a5566", "#566273", "#647080", "#75818f", "#8a959f")

# The color of the buildings, and the share of windows with a light on.
BUILDINGS = {
    Phase.DAY: ("#6f8797", 0),
    Phase.LOW_SUN: ("#6a5a78", 0.3),
    Phase.SUNSET: ("#6a5a78", 0.3),
    Phase.DUSK: ("#322f57", 0.5),
    Phase.NIGHT: ("#141b38", 0.42),
}

DARK, SPIRE, BRICK = "#0a0e20", "#e8c46a", "#a2523f"
OFFICE_LIGHT = "#ffe08a"
SNOW = "#f2f6f8"
WINDOWS = AMBER, "#ffbf66", "#ffe6b0", "#bfe0ff"
CLOUD = ("...ooooo......", ".ooooooooo.oo.", "oooooooooooooo", "oooooooooooooo")
CLOUDS = (62, 18), (186, 26), (248, 12)
MORE_CLOUDS = (20, 10), (110, 12), (150, 22), (216, 16), (270, 30)
MOONLIGHT, CRATER, MOON = "#f3ecd0", "#d9cfae", 6  # Its colors and its radius.
CRATERS = {(-2, -2), (-1, -2), (-2, -1), (2, 1), (2, 2), (3, 1), (-1, 3), (1, -4)}
LIGHTNING = "#eef2ff"
BOLT = (210, 14), (200, 34), (207, 37), (196, 62), (204, 65), (195, 96)
BRANCH = (200, 53), (189, 63), (191, 66), (185, 76)
HOUSES = (  # Width, top and paint.
    (17, 128, "#a85d48"),
    (15, 138, "#c9a27a"),
    (18, 132, "#7d8794"),
    (14, 142, "#b9876a"),
    (20, 136, "#8a6a72"),
    (24, 141, "#c2b49c"),
)
FIREWORKS = {
    Party.NEW_YEAR: ("#ffcf3f", "#ff6fb0", "#6fd3ff"),
    Party.PAKISTAN: ("#3fd07f", WHITE),
    Party.GERMANY: ("#ffcf3f", "#ff4a4a"),
}
GLOW = (0, 0.4, 0.65, 0.9, 1)  # The light in a window, by how busy I was that day.
OFFICES, FLOORS = (84, 80, 86, 82), 13  # The top of each tower, and its weeks.
TOWER = 230  # Left edge of the television tower's mast.


def sky(scene: Scene) -> Sky:
    """The colors of the sky."""
    if scene.phase is Phase.DAY and not scene.clear:
        return STORM_DAY if scene.live.weather is Weather.STORM else GREY_DAY
    return SKY[scene.phase]


def sky_at(colors: Sky, y: int) -> str:
    """The color of the sky in one row of pixels."""
    return colors[max(0, min(4, y * 5 // 110))]


@dataclass(frozen=True)
class Town:
    """The colors of the city at one moment."""

    sky: Sky
    ink: str  # The buildings.
    lit: float  # Share of windows with a light on.
    day: bool
    snow: bool  # It lies on the roofs all winter.

    @classmethod
    def at(cls, scene: Scene) -> "Town":
        """The city in the light of this scene."""
        day = scene.phase is Phase.DAY
        ink, lit = BUILDINGS[scene.phase]
        if day and not scene.clear:
            ink, lit = "#74818c", 0.18
        if scene.phase is Phase.NIGHT and scene.now.hour < 6:
            lit = 0.14
        snow = scene.season is Season.WINTER or scene.live.weather is Weather.SNOW
        return cls(sky(scene), ink, lit, day, snow)

    @property
    def near(self) -> str:
        """The color of the closest shapes."""
        return mix(self.ink, DARK, 0.12)

    @property
    def white(self) -> str:
        """Snow in this light."""
        return SNOW if self.day else mix(SNOW, self.ink, 0.3)

    def window(self, off: str) -> str:
        """A window that is lit when any window in the city is."""
        return AMBER if self.lit else off

    def block(
        self,
        s: Layer,
        chance: random.Random,
        x: int,
        top: int,
        w: int,
        face: str,
        step: tuple[int, int] = (3, 4),
    ) -> None:
        """One building, with a window every `step` pixels."""
        self.walls(s, x, top, w, face)
        off = self.unlit(face)
        for y in range(top + 3, LOFT_FLOOR - 2, step[1]):
            for q in range(x + 2, x + w - 2, step[0]):
                if chance.random() < 0.8:
                    color = chance.choice(WINDOWS) if chance.random() < self.lit else off
                    s.rect(q, y, 1 if step[0] < 4 else 2, 2, color)

    def walls(self, s: Layer, x: int, top: int, w: int, face: str) -> None:
        """A building without windows."""
        s.rect(x, top, w, LOFT_FLOOR - top, face)
        s.rect(x, top, 1, LOFT_FLOOR - top, mix(face, self.sky[4], 0.25))
        s.rect(x + w - 1, top, 1, LOFT_FLOOR - top, mix(face, DARK, 0.25))
        if self.snow:
            s.rect(x, top, w, 1, self.white)

    def unlit(self, face: str) -> str:
        """A dark window in a wall."""
        return mix(face, self.sky[3] if self.day else DARK, 0.35)


def city(room: Canvas) -> None:
    """The view, from the sky to the drops on the pane."""
    town = Town.at(room.scene)
    heaven(room, town)
    clouds(room)
    lightning(room)
    far_side(room, town)
    fog(room, town, 0.92, 0.6)
    middle(room, town)
    fog(room, town, 0.6, 0.3)
    houses(room, town)
    trees(room, town.near, town.white)
    riverside(room, town)
    train(room)
    if room.scene.dark:
        beacons = room.layer(Motion.FIRST, "animation-duration:3s", glow=True)
        for x, y in ((TOWER, 11), (116, 29), (74, 33)):
            beacons.dot(x, y, "#ff5a4f")
    room.place(fireworks, 136, 8)
    falling(room)


def heaven(room: Canvas, town: Town) -> None:
    """The sky with the sun, or with the moon and the stars."""
    scene = room.scene
    s = room.layer(glow=True)
    for y in range(H):
        s.rect(0, y, W, 1, sky_at(town.sky, y))
    if not scene.clear:
        return
    hour = scene.now.hour + scene.now.minute / 60
    if not scene.dark:
        x = 50 + round(max(0, min(1, (hour - 5) / 16)) * 225)
        s.disc(x, 46 - round(max(0, min(scene.sun, 50)) / 2), 7, 7, "#fff2b0")
    if scene.phase is Phase.NIGHT:
        chance = random.Random(5)
        for n in range(3):
            stars = room.layer(Motion.TWINKLE, delay=n * 1.3, glow=True)
            for _ in range(22):
                x = GLASS_LEFT + chance.randrange(GLASS_RIGHT - GLASS_LEFT)
                stars.dot(x, 8 + round(chance.random() ** 1.5 * 56), "#dfe6ff")
    if scene.phase <= Phase.DUSK:
        moon(room, 56 + round(min(((hour - 15) % 24) / 16, 1) * 220), 20, town.sky[0])


def moon(room: Canvas, cx: int, cy: int, dark: str) -> None:
    """Tonight's moon. It grows from the right, and the part in shadow is only just there."""
    s = room.layer(glow=True)
    age = moon_age(room.scene.now)
    for y in range(-MOON, MOON + 1):
        half = math.sqrt(MOON**2 - y**2)
        edge = math.cos(2 * math.pi * age) * half  # Where the light starts in this row.
        for x in range(-math.floor(half), math.floor(half) + 1):
            lit = x > edge if age < 0.5 else x < -edge
            face = CRATER if (x, y) in CRATERS else MOONLIGHT
            s.dot(cx + x, cy + y, face if lit else mix(dark, MOONLIGHT, 0.1))


def clouds(room: Canvas) -> None:
    """A few clouds on a clear day, and more in bad weather. Fog hides them."""
    scene = room.scene
    if (scene.clear and scene.dark) or scene.live.weather is Weather.FOG:
        return
    s = room.layer(Motion.CLOUD, glow=True)
    if scene.dark:
        tone = "#39415c"
    elif scene.clear:
        tone = WHITE
    else:
        tone = mix(sky(scene)[4], WHITE, 0.5)
    for x, y in CLOUDS if scene.clear else CLOUDS + MORE_CLOUDS:
        s.art(x, y, CLOUD, {"o": tone})


def lightning(room: Canvas) -> None:
    """In a thunderstorm the sky lights up, with a bolt that strikes behind the city."""
    if room.scene.live.weather is not Weather.STORM:
        return
    s = room.layer(Motion.FLASH, glow=True)
    s.rect(GLASS_LEFT, 8, GLASS_RIGHT - GLASS_LEFT, LOFT_FLOOR - 8, f"{LIGHTNING}40")
    for corners, thick in ((BOLT, 2), (BRANCH, 1)):
        for (x, y), (to_x, to_y) in pairwise(corners):
            steps = max(abs(to_x - x), to_y - y)
            for n in range(steps + 1):
                spot = x + round((to_x - x) * n / steps), y + round((to_y - y) * n / steps)
                s.rect(*spot, thick, 1, LIGHTNING)


def flash(room: Canvas) -> None:
    """The lightning, as the room sees it."""
    if room.scene.live.weather is Weather.STORM:
        room.layer(Motion.FLASH, glow=True).rect(0, 0, W, H, f"{LIGHTNING}24")


def fog(room: Canvas, town: Town, high: float, low: float) -> None:
    """Fog in front of what is drawn so far, from its share `high` up to `low` at the river."""
    if room.scene.live.weather is not Weather.FOG:
        return
    s = room.layer(glow=True)
    tone = "#c6cdd2" if town.day else mix(town.sky[4], "#8f98ad", 0.3)
    for y in range(8, LOFT_FLOOR):
        share = high + (low - high) * (y // 12 * 12) / LOFT_FLOOR
        s.rect(GLASS_LEFT, y, GLASS_RIGHT - GLASS_LEFT, 1, f"{tone}{round(share * 255):02x}")
    banks = room.layer(Motion.CLOUD, glow=True)
    chance = random.Random(3)
    for _ in range(9):
        x, y, w = 40 + chance.randrange(220), 40 + chance.randrange(90), 30 + chance.randrange(30)
        for row, inset in enumerate((8, 2, 0, 5)):
            banks.rect(x + inset, y + row, w - 2 * inset, 1, f"{tone}66")


def far_side(room: Canvas, town: Town) -> None:
    """The far skyline, the towers and the television tower."""
    s = room.layer(glow=True)
    chance = random.Random(21)
    x = 0
    while x < W:
        w = chance.choice((7, 9, 12))
        top = 62 + chance.randrange(20)
        s.rect(x, top, w, LOFT_FLOOR - top, mix(town.ink, town.sky[4], 0.62))
        x += w
    for x, top, w in ((58, 40, 11), (70, 34, 9), (112, 30, 12), (126, 36, 10), (266, 54, 10)):
        town.block(s, chance, x, top, w, mix(town.ink, town.sky[4], 0.46), (3, 5))
    if room.scene.phase <= Phase.DUSK:
        tone = mix(town.ink, "#c3cbe6", 0.42)
    else:
        tone = mix(town.ink, town.sky[4], 0.12)
    s.rect(TOWER, 12, 1, 22, tone)
    s.rect(TOWER, 16, 1, 3, TERRACOTTA)
    s.rect(TOWER, 23, 1, 3, TERRACOTTA)
    s.rect(TOWER - 1, 34, 3, 6, tone)
    s.disc(TOWER, 45, 6, 6, tone)
    s.disc(TOWER - 2, 43, 2, 2, mix(tone, WHITE, 0.45))
    s.rect(TOWER - 6, 46, 13, 1, town.window(mix(tone, WHITE, 0.2)))
    for y in range(51, LOFT_FLOOR):
        half = 1 + (y - 51) // 30
        s.rect(TOWER - half, y, 2 * half + 1, 1, tone)
        s.dot(TOWER - half, y, mix(tone, town.sky[4], 0.35))


def middle(room: Canvas, town: Town) -> None:
    """The blocks in the middle, and the cathedral in front of them."""
    s = room.layer(glow=True)
    chance = random.Random(8)
    tone = mix(town.ink, town.sky[4], 0.22)
    x = 2
    while x < W:
        w = chance.choice((13, 16, 19))
        top = chance.choice((62, 70, 76, 84, 92))
        if x + w > 208 and x < 252:  # Keep the television tower in view.
            top = max(top, 94)
        face = mix(tone, chance.choice(("#8d6f63", "#5b7288", "#7a7f8c")), 0.22)
        town.block(s, chance, x, top, w, face)
        if chance.random() < 0.4:
            s.rect(x + w // 2, top - 6, 1, 6, tone)
        x += w + chance.choice((0, 0, 1))
    offices(s, town, room.scene.live.weeks)
    copper = mix("#5fa08f", town.ink, 0.25 if town.day else 0.62)
    stone = mix("#b7ab98", town.ink, 0.3 if town.day else 0.7)
    s.rect(247, 118, 34, 60, stone)
    s.disc(264, 116, 10, 11, copper)
    s.rect(254, 117, 21, 3, mix(stone, WHITE, 0.2))
    s.rect(264, 99, 1, 7, SPIRE)
    s.rect(262, 103, 5, 2, copper)
    for x in (250, 276):
        s.disc(x, 117, 3, 5, copper)
        s.rect(x, 110, 1, 3, SPIRE)
    for x in range(256, 274, 4):
        s.rect(x, 122, 2, 8, town.window(mix(stone, "#1a2030", 0.4)))


def offices(s: Layer, town: Town, weeks: tuple[Week, ...]) -> None:
    """My year on GitHub: a tower for each quarter, a floor for each week, a window for each day.

    The towers grow. The newest week is the top floor of the tower on the right.
    """
    face = mix(town.ink, DARK, 0.3)
    off = town.unlit(face)
    year = weeks[-len(OFFICES) * FLOORS :]
    for n, week in enumerate(year):
        tower, floor = divmod(n, FLOORS)
        x, top = 186 + tower * 17, OFFICES[tower]
        if floor == 0:
            town.walls(s, x, top, 17, face)
        y = top + 3 * (FLOORS - floor)
        for day, busy in enumerate(week):
            s.rect(x + 2 + day * 2, y, 1, 2, mix(off, OFFICE_LIGHT, GLOW[busy.level]))


def houses(room: Canvas, town: Town) -> None:
    """The houses at the river."""
    s = room.layer(glow=True)
    chance = random.Random(12)
    near, day = town.near, town.day
    roof = town.white if town.snow else mix("#8f4a3a", near, 0.3 if day else 0.7)
    x = 180
    for w, top, paint in HOUSES:
        town.block(s, chance, x, top, w, mix(paint, near, 0.35 if day else 0.72), (4, 5))
        s.rect(x, top - 2, w, 2, roof)
        s.rect(x + 3, top - 5, 2, 4, near)
        x += w


def riverside(room: Canvas, town: Town) -> None:
    """The water and the railway bridge."""
    s = room.layer(glow=True)
    chance = random.Random(13)
    near, day = town.near, town.day
    water = mix(town.sky[2], town.ink, 0.4)
    s.rect(180, 166, 110, 14, water)
    for _ in range(60):
        x, y = 180 + chance.randrange(106), 167 + chance.randrange(11)
        w = chance.choice((2, 4, 6))
        shine = mix(water, chance.choice(WINDOWS), 0.45) if town.lit else mix(water, WHITE, 0.25)
        s.rect(x, y, w, 1, shine)
    s.rect(180, 157, 110, 3, mix(BRICK, near, 0.2 if day else 0.55))
    if town.snow:
        s.rect(180, 157, 110, 1, town.white)
    s.rect(180, 160, 110, 1, near)
    for x in range(182, 290, 13):
        s.rect(x, 160, 3, 8, mix(BRICK, near, 0.3 if day else 0.6))


def train(room: Canvas) -> None:
    """A yellow train that crosses the bridge."""
    s = room.slide(190 * SCALE, 14, 95)
    s.rect(134, 151, 42, 6, "#f2c230")
    s.rect(134, 156, 42, 1, "#4a4030")
    for x in range(136, 174, 5):
        s.rect(x, 152, 3, 2, "#fff3c4" if room.scene.dark else "#33404d")


def fireworks(room: Canvas) -> None:
    """Fireworks over the city on a party night."""
    party = room.scene.party
    if not party or not room.scene.dark:
        return
    colors = FIREWORKS[party]
    for n, (x, y) in enumerate(((68, 24), (88, 22), (71, 38))):
        origin = f"transform-origin:{x * SCALE}px {y * SCALE}px"
        burst = room.layer(Motion.BOOM, origin, delay=n * 1.1, glow=True)
        for k in range(12):
            for radius in (3, 5):
                angle = math.radians(k * 30 + radius * 3)
                burst.dot(
                    round(x + math.cos(angle) * radius),
                    round(y + math.sin(angle) * radius),
                    colors[(n + radius) % len(colors)],
                )


def falling(room: Canvas) -> None:
    """Rain or snow in front of the city."""
    if not room.scene.wet:
        return
    rain = room.scene.live.weather is not Weather.SNOW
    s = room.layer(Motion.RAIN if rain else Motion.SNOW, glow=True)
    chance = random.Random(2)
    width = GLASS_RIGHT - GLASS_LEFT
    for _ in range(170):
        x, y = GLASS_LEFT + chance.randrange(width), chance.randrange(H)
        for top in (y, y - H):
            s.rect(x, top, 1, 3 if rain else 1, "#a9c6e2" if rain else WHITE)
    if rain:
        drops = room.layer(glow=True)
        for _ in range(46):
            x, y = GLASS_LEFT + chance.randrange(width), 10 + chance.randrange(150)
            drops.rect(x, y, 1, chance.choice((1, 2, 4)), "#d5e6f5")
