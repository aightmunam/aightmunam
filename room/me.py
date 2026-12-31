"""Me, and what I am doing at this hour."""

from dataclasses import dataclass

from .brushes import barca_stripes, football, slant
from .canvas import Canvas, Draw
from .colors import (
    BLUE,
    BURGUNDY,
    CARAMEL,
    CORAL,
    GLINT,
    GOLD,
    IVORY,
    LEATHER_DARK,
    LINEN,
    NAVY,
    ORANGE,
    OXBLOOD,
    RED,
    SHEET,
    SOLE,
    SOOT,
    TEAL,
    WHITE,
    WOOD_DARK,
    mix,
)
from .layer import Layer
from .lounge import beanbag_body
from .motion import Motion
from .plan import BED, CHAIR, SOFA, YOGA_MAT
from .scene import Activity, Scene, Season

SKIN, SKIN_DARK, EYE, MUSTACHE = "#c68e63", "#a8734b", "#1c1414", "#46291f"
PAPER = "#f4ead2"
SHORTS = "#33457a"
MAT, MAT_EDGE = "#7a5ea8", "#4f3b75"
# Tie and stripe, Monday to Sunday.
TIES = (
    (RED, "#e9a04e"),
    ("#2f6f5a", "#e8d8a8"),
    (ORANGE, "#7a2a14"),
    ("#7a2e5a", "#e8b0a0"),
    ("#e2a63c", BURGUNDY),
    ("#3f8f9a", LINEN),
    ("#a8242c", LINEN),
)


# In clothes: "t" is the blazer or the sweater, "d" its trim or cable, "s" the shirt, "w" the
# collar, "a" and "b" the striped tie, "g" a gold button and "p" the pocket square.
BLAZER_FRONT = (
    "tdwwaawwdt",
    "tddwabwddt",
    "ttdsbasdtt",
    "ttddaaddpp",
    "tttdabdttt",
    "tttdbadttt",
    "ttttddtttt",
    "ttttdgtttt",
    "ttttdttttt",
    "ttttdgtttt",
    "ttttdttttt",
    "ttttdttttt",
)
KNIT_FRONT = (
    "snwwaawwns",
    "stnwabwnts",
    "sttnbantts",
    "stttnnttts",
    "sdttddttds",
    "stdtddtdts",
    "sdtdttdtds",
    "stdtddtdts",
    "sdttddttds",
    "stdttttdts",
    "snnnnnnnns",
    "stttttttts",
)
DRAPED_FRONT = (
    "ttwwaawwtt",
    "tdtwabwtdt",
    "tddsbasddt",
    "sttsaastts",
    "stdsabsdts",
    "sttsbastts",
    "stdsaasdts",
    "ssssabssss",
    "ssssbassss",
    "ssssaassss",
    "ssssssssss",
    "ssssssssss",
)
BLAZER_BACK = ("ttttttttdttttttt",) * 13
KNIT_BACK = ("stdttdttttdttdts", "sttddttttttddtts") * 6 + ("snnnnnnnnnnnnnns",)
DRAPED_BACK = ("ttdttdttttdttdtt", "tttddttttttddttt") * 4 + ("ssssssssssssssss",) * 5

HOODIE_BACK = ("tttttttttttttttt",) * 13


@dataclass(frozen=True)
class Outfit:
    """What I wear with the tie."""

    front: tuple[str, ...]
    back: tuple[str, ...]
    top: str  # The blazer or the sweater.
    trim: str
    shirt: str
    slacks: str
    sleeve: str
    forearm: str  # My sleeve, or my skin when the sleeves are rolled up.
    forearm_dark: str
    cuff: str
    ankle: str

    def colors(self, scene: Scene) -> dict[str, str]:
        """The color of each letter in the clothes."""
        tie, stripe = TIES[scene.now.weekday()]
        return {
            "t": self.top,
            "d": self.trim,
            "n": NAVY,
            "s": self.shirt,
            "w": "#fffaf0",
            "a": tie,
            "b": stripe,
            "g": GOLD,
            "p": WHITE,
        }

    def upper_arm(self, s: Layer, x: int, y: int, h: int, w: int = 2) -> None:
        """An arm down from the shoulder. A rolled sleeve ends after three pixels."""
        s.rect(x, y, w, h, self.forearm)
        s.rect(x, y, w, 3, self.sleeve)

    def arm(
        self, s: Layer, x: int, y: int, h: int, w: int = 2, *, with_watch: bool = False
    ) -> None:
        """A whole arm down to the cuff, and on my left wrist the watch."""
        self.upper_arm(s, x, y, h, w)
        s.rect(x, y + h - 1 - with_watch, w, 1, self.cuff)
        if with_watch:
            watch(s, x, y + h - 1, w)


OXFORD = "#a9cbe6"
BLAZER = Outfit(
    front=BLAZER_FRONT,
    back=BLAZER_BACK,
    top="#2a3a68",
    trim="#1a2547",
    shirt=OXFORD,
    slacks="#d3bf94",
    sleeve="#33457a",
    forearm="#33457a",
    forearm_dark="#25335c",
    cuff=WHITE,
    ankle=BURGUNDY,
)
KNIT = Outfit(
    front=KNIT_FRONT,
    back=KNIT_BACK,
    top=IVORY,
    trim="#cdbf9f",
    shirt=OXFORD,
    slacks="#a68a68",
    sleeve=OXFORD,
    forearm=OXFORD,
    forearm_dark="#86add0",
    cuff=WHITE,
    ankle=NAVY,
)
DRAPED = Outfit(
    front=DRAPED_FRONT,
    back=DRAPED_BACK,
    top=NAVY,
    trim="#46557f",
    shirt=OXFORD,
    slacks="#ece4d0",
    sleeve=OXFORD,
    forearm=SKIN,
    forearm_dark=SKIN_DARK,
    cuff=SKIN,
    ankle=SKIN,
)


HOODIE = Outfit(  # Only seen from behind.
    front=HOODIE_BACK,
    back=HOODIE_BACK,
    top="#8d93a1",
    trim="#6b7180",
    shirt="#a9aebb",
    slacks=SHORTS,
    sleeve="#8d93a1",
    forearm="#8d93a1",
    forearm_dark="#6b7180",
    cuff="#6b7180",
    ankle=WHITE,
)


def outfit(scene: Scene) -> Outfit:
    """A blazer on weekdays, a cable-knit vest at the weekend, and rolled sleeves in summer.

    When I code past my bedtime, I wear a hoodie.
    """
    if scene.up_late:
        return HOODIE
    if scene.season is Season.SUMMER:
        return DRAPED
    return KNIT if scene.now.weekday() >= 5 else BLAZER


def watch(s: Layer, x: int, y: int, w: int = 1, h: int = 1) -> None:
    """A gold watch with a light dial, across the wrist."""
    s.rect(x, y, w, h, GOLD)
    s.dot(x + w // 2, y + h // 2, WHITE)


# Curly hair to the shoulders: "#" is hair, "o" is the light on a curl.
CURLS = {"#": "#241c1c", "o": "#54392f"}
FACE = ("..mm..", "mmmmmm", "..nn..")  # Mustache, and the shade below it.
HAIR_FRONT = [
    "...##.##.##...",
    "..##o###o###..",
    ".#o###o###o##.",
    "###o####o###o#",
    "#o###o####o###",
    "###o##o..##o##",
    "##o........###",
    "#o#........#o#",
    "###........o##",
    ".#o........##.",
    "###........#o#",
    "#o##......#o##",
    ".##........o#.",
]
HAIR_BACK = [
    *HAIR_FRONT[:5],
    "###o##o###o###",
    "##o####o####o#",
    "#o###o####o###",
    "####o###o###o#",
    ".#o###o###o##.",
    "###o####o###o#",
    "#o###o####o###",
    ".##.##o##.##..",
    ".#...##....#..",
]
HOOD = (  # Up, from behind, with some curls below it.
    "....tttttt....",
    "..tttttttttt..",
    ".ttttttsttttt.",
    ".ttttttsttttt.",
    "tttttttstttttt",
    "tttttttstttttt",
    "tttttttstttttt",
    "tttttttstttttt",
    "tttttttstttttt",
    "dttttttstttttd",
    ".dtttttsttttd.",
    "#oddttttttdd#o",
    "##o#dddddd#o##",
    ".#.#......#.#.",
)
SIDE = (  # My head from the side, with my face up: "k" is skin, "n" its shade, "e" the eyelid.
    "..........k.....",
    "...###kkkkkmkk..",
    "..#o##kkkkkmmkk.",
    ".##o##kkekkmmkk.",
    "##o##o#kekkkkkk.",
    "#o##o##okkkkkkn.",
    "##o##o##kkknnnkk",
    "#o##o##o##.nkkkk",
    "##o##o##o#..kkkk",
    ".##.##.##.......",
)

HAIR_DOWN = (  # My head between my arms, upside down.
    "...kkkk....",
    "..#kkkkk...",
    ".##kmmmk#..",
    "#o#kkkkk##.",
    "##okekek#o#",
    "#o##kkk##o#",
    "###o###o###",
    ".#o##o##o#.",
    "..##.##.#..",
)

SIDE_COLORS = CURLS | {"k": SKIN, "n": SKIN_DARK, "m": MUSTACHE, "e": EYE}

BOOK = (  # Open, from outside: the back, the spine and the front with its title.
    "######gg#gggg#",
    "######dd######",
    "######dd##gg##",
    "######dd#gggg#",
    "######dd##gg##",
    "######gg######",
    "dddddddddddddd",
)


def head(s: Layer, x: int, y: int) -> None:
    """My face, from the front."""
    s.rect(x + 1, y + 4, 8, 7, SKIN)
    face(s, x + 2, y + 8)
    for eye in (3, 6):
        s.rect(x + eye, y + 6, 1, 2, EYE)
    s.rect(x + 2, y + 11, 6, 1, SKIN_DARK)
    s.art(x - 2, y - 1, HAIR_FRONT, CURLS)


def face(s: Layer, x: int, y: int) -> None:
    """My mustache. The eyes depend on what I do."""
    s.art(x, y, FACE, {"n": SKIN_DARK, "m": MUSTACHE})


def shut_eyes(s: Layer, x: int, y: int) -> None:
    """Closed eyes, for a head at (x, y)."""
    for eye in (2, 6):
        s.rect(x + eye, y + 6, 2, 1, SKIN)
        s.rect(x + eye, y + 7, 2, 1, EYE)


def head_back(s: Layer, x: int, y: int) -> None:
    """My hair, from behind."""
    s.art(x - 2, y - 1, HAIR_BACK, CURLS)


def headphones(s: Layer, x: int, y: int) -> None:
    """Red headphones for a head at (x, y)."""
    s.rect(x + 1, y - 1, 8, 1, CORAL)
    for band, cup in ((0, -1), (9, 9)):
        s.rect(x + band, y, 1, 3, CORAL)
        s.rect(x + cup, y + 3, 2, 5, CORAL)


def shoe_colors(scene: Scene) -> tuple[str, str, str]:
    """Upper, detail and sole: boots in rain or snow, loafers on weekdays, or sneakers."""
    if scene.wet:
        return LEATHER_DARK, CARAMEL, SOLE
    return (OXBLOOD, GOLD, "#2a0f12") if scene.now.weekday() < 5 else (RED, RED, WHITE)


def shoe(scene: Scene, s: Layer, x: int, y: int, w: int = 4) -> None:
    """A shoe on the floor. A boot also covers the ankle."""
    upper, detail, sole = shoe_colors(scene)
    s.rect(x, y, w, 1, upper)
    if scene.wet:
        s.rect(x, y - 2, w, 2, upper)
        s.rect(x, y - 2, w, 1, detail)
    else:
        s.dot(x + w // 2, y, detail)
    s.rect(x, y + 1, w, 1, sole)


def dressed(scene: Scene, s: Layer, x: int, y: int, h: int = 11) -> None:
    """My clothes and the tie of the day, from the front."""
    wear = outfit(scene)
    s.art(x, y, wear.front[:h], wear.colors(scene))


def from_behind(scene: Scene, s: Layer, x: int, y: int, h: int) -> None:
    """My clothes from behind."""
    wear = outfit(scene)
    s.art(x, y, wear.back[:h], wear.colors(scene))


def at_desk(room: Canvas) -> None:
    """Typing, seen from behind."""
    forearm = outfit(room.scene).forearm
    s = room.layer()
    from_behind(room.scene, s, 123, 74, 10)
    if room.scene.up_late:
        s.art(124, 63, HOOD, CURLS | HOODIE.colors(room.scene))
    else:
        head_back(s, 126, 64)
    if room.scene.doing is Activity.PC:
        headphones(s, 126, 64)
    for hands, left, right in zip(room.flip(0.5), (0, 1), (1, 0), strict=True):
        hands.rect(120, 75 - left, 3, 5, forearm)
        hands.rect(119, 74 - left, 3, 2, SKIN)
        watch(hands, 120, 76 - left, 3)
        hands.rect(139, 75 - right, 3, 5, forearm)
        hands.rect(140, 74 - right, 3, 2, SKIN)


def at_tv(room: Canvas) -> None:
    """In the beanbag: with the controller, or cheering in the Barcelona shirt."""
    wear = outfit(room.scene)
    cheering = room.scene.doing is Activity.MATCH
    s = room.layer()
    if cheering:
        barca_stripes(s, 207, 98, 16, 13)
    else:
        from_behind(room.scene, s, 207, 98, 13)
    for moving, lift in zip(room.flip(1.6 if cheering else 0.7), (0, 1), strict=True):
        head_back(moving, 210, 88 - lift * cheering)
        if cheering:
            for x in (204, 223):
                moving.rect(x, 101 - lift * 7, 3, 7, BLUE)
                moving.rect(x, 108 - lift * 16, 3, 2, SKIN)
            watch(moving, 204, 107 - lift * 13, 3)
        else:
            wear.arm(moving, 204, 101 - lift, 7, 3, with_watch=True)
            wear.arm(moving, 223, 101, 7, 3)
    s = room.layer()
    beanbag_body(s, 113, 4.7)


def blanket(s: Layer, lift: int) -> None:
    """The blanket over my chest, my legs and my feet."""
    for x, w, top in ((22, 5, 84), (27, 9, 83), (36, 13, 85), (49, 6, 83)):
        s.rect(x, top - lift, w, 97 - top + lift, BURGUNDY)
        s.rect(x, top - lift, w, 1, "#a8404c")
    s.rect(22, 84 - lift, 4, 13 + lift, SHEET)
    s.rect(26, 91, 29, 1, "#66242f")


def sleep(room: Canvas) -> None:
    """In bed on my back, breathing slowly."""
    room.layer().art(7, 78, SIDE, SIDE_COLORS)
    for moving, lift in zip(room.flip(4), (0, 1), strict=True):
        blanket(moving, lift)
    for n in range(3):
        z = room.layer(Motion.RISE, delay=n * 1.6, glow=True)
        z.art(22 + n * 5, 72 - n * 4, ("zzzz", "..z.", ".z..", "zzzz"), {"z": "#e6ebff"})


def seated(scene: Scene, s: Layer, x: int, y: int) -> Outfit:
    """My clothes when I sit with an ankle on the other knee, for a head at (x, y)."""
    wear = outfit(scene)
    s.rect(x - 2, y + 11, 14, 11, wear.sleeve)
    dressed(scene, s, x, y + 11)
    shade = mix(wear.slacks, SOOT, 0.3)
    s.rect(x, y + 25, 4, 4, shade)  # The leg on the floor.
    s.rect(x, y + 29, 4, 1, wear.ankle)
    shoe(scene, s, x - 1, y + 30, 5)
    s.rect(x - 1, y + 21, 14, 4, wear.slacks)  # The leg across it, with the knee on the right.
    s.rect(x + 13, y + 22, 1, 2, wear.slacks)
    s.rect(x + 4, y + 25, 8, 1, shade)
    s.rect(x - 2, y + 22, 1, 3, wear.ankle)
    upper, detail, sole = shoe_colors(scene)
    s.rect(x - 5, y + 20, 3, 5, upper)
    s.dot(x - 4, y + 22, detail)
    s.rect(x - 6, y + 20, 1, 5, sole)
    return wear


def read(room: Canvas) -> None:
    """In the Barcelona chair with a book."""
    s = room.layer()
    x, y = CHAIR[0] + 7, CHAIR[1] - 6
    wear = seated(room.scene, s, x, y)
    head(s, x, y)
    wear.arm(s, x - 4, y + 12, 7, 3)
    wear.arm(s, x + 11, y + 12, 7, 3, with_watch=True)
    s.rect(x - 1, y + 13, 12, 1, PAPER)
    s.art(x - 2, y + 14, BOOK, {"#": TEAL, "d": "#174a52", "g": GOLD})
    for hand in (x - 3, x + 11):
        s.rect(hand, y + 18, 2, 3, SKIN)
    room.layer(Motion.PAGE).rect(x + 3, y + 11, 4, 3, PAPER)


def coffee(room: Canvas) -> None:
    """In the kitchen with a cup."""
    wear = outfit(room.scene)
    s = room.layer()
    x, y = 92, 82
    dressed(room.scene, s, x, y + 11)
    s.rect(x + 1, y + 22, 8, 4, wear.slacks)
    s.rect(x + 1, y + 22, 8, 1, WOOD_DARK)
    s.rect(x + 4, y + 22, 2, 1, GOLD)
    for leg, foot in ((1, 0), (6, 6)):
        s.rect(x + leg, y + 26, 3, 6, wear.slacks)
        s.rect(x + leg, y + 31, 3, 1, wear.ankle)
        shoe(room.scene, s, x + foot, y + 32)
    wear.arm(s, x - 2, y + 12, 8)
    s.rect(x - 2, y + 20, 2, 2, SKIN)
    head(s, x, y)
    for moving, up in zip(room.flip(5), (0, 3), strict=True):
        wear.upper_arm(moving, x + 10, y + 12, 6)
        moving.rect(x + 8, y + 16 - up, 4, 2, wear.forearm_dark)
        moving.rect(x + 7, y + 13 - up, 4, 4, RED)
        moving.rect(x + 11, y + 14 - up, 1, 2, RED)
        watch(moving, x + 11, y + 16 - up, h=2)
        moving.rect(x + 7, y + 13 - up, 4, 1, "#5a3422")
    for n in range(2):
        steam = room.layer(Motion.RISE, delay=n * 2.4)
        steam.art(x + 12 + n * 2, y + 8 - n * 2, ("o.", ".o", "o."), {"o": IVORY})


def music(room: Canvas) -> None:
    """On the sofa, headphones on, eyes shut."""
    s = room.layer()
    x, y = 138, 74
    wear = seated(room.scene, s, x, y)
    wear.arm(s, x - 4, y + 13, 9, 3)
    s.rect(x - 3, y + 21, 3, 2, SKIN)
    for moving, nod in zip(room.flip(1.2), (0, 1), strict=True):
        wear.arm(moving, x + 11, y + 13, 8, 3, with_watch=True)
        head(moving, x, y + nod)
        headphones(moving, x, y + nod)
        shut_eyes(moving, x, y + nod)
        moving.rect(x + 10, y + 21 - nod, 3, 2, SKIN)
    dark = room.scene.dark
    for n in range(3):
        note = room.layer(Motion.RISE, delay=n * 1.6, glow=dark)
        color = "#ffd98a" if dark else SOOT
        note.art(151 + n * 3, 69 - n * 3, (".oo", ".o.", "oo.", "oo."), {"o": color})


def play_football(room: Canvas) -> None:
    """Keepy-uppies in the Barcelona kit."""
    s = room.layer()
    x, y = 214, 80
    barca_stripes(s, x, y + 11, 10, 11)
    s.rect(x + 1, y + 22, 8, 4, BLUE)
    for leg, foot in ((1, 0), (6, 6)):
        s.rect(x + leg, y + 26, 3, 6, SKIN)
        s.rect(x + foot, y + 32, 4, 2, "#e8e4da")
    for side in (-2, 10):
        s.rect(x + side, y + 12, 2, 5, BLUE)
        s.rect(x + side, y + 17, 2, 4, SKIN)
    watch(s, x + 10, y + 19, 2)
    head(s, x, y)
    football(room.layer(Motion.KEEPUP), x + 10, y + 25)


def tee(s: Layer, x: int, y: int) -> None:
    """A cream T-shirt with a navy collar and navy cuffs."""
    s.rect(x - 2, y + 1, 14, 3, IVORY)
    s.rect(x - 2, y + 4, 14, 1, NAVY)
    s.rect(x, y, 10, 11, IVORY)
    s.rect(x + 2, y, 6, 2, NAVY)
    s.rect(x + 3, y, 4, 1, SKIN)


def headband(s: Layer, x: int, y: int) -> None:
    """A white headband with a red stripe, for a head at (x, y)."""
    s.rect(x - 1, y + 3, 12, 1, WHITE)
    s.rect(x - 1, y + 4, 12, 1, RED)


def mat(s: Layer) -> None:
    """The mat in front of the kitchen island. It is only there while I use it."""
    x, y = YOGA_MAT
    s.rect(x, y, 46, 2, MAT)
    s.rect(x, y + 2, 46, 1, MAT_EDGE)


def workout(room: Canvas) -> None:
    """Push-ups in the first half of the hour, then dumbbells."""
    if room.scene.now.minute < 30:
        mat(room.layer())
        for moving, drop in zip(room.flip(2.4), (0, 9), strict=True):
            push_up(moving, drop)
    else:
        for moving, left_up in zip(room.flip(2.4), (True, False), strict=True):
            curl(moving, left_up=left_up)


# My body from the shoulders to the shoes: where each part ends, its color and its height.
PLANK = (
    (12, IVORY, 6),
    (18, SHORTS, 5),
    (24, SKIN, 3),
    (25, WHITE, 3),
    (26, RED, 3),
    (29, WHITE, 3),
)


def push_up(s: Layer, drop: int) -> None:
    """My body straight from the shoulders to the shoes, with my chest `drop` pixels down."""
    x, floor = YOGA_MAT[0] + 14, YOGA_MAT[1]
    chest, heels = floor - 19 + drop, floor - 6
    for i in range(29):
        color, h = next((color, h) for end, color, h in PLANK if i < end)
        s.rect(x + i, chest + round((heels - chest) * i / 28), 1, h, color)
    s.rect(x + 27, floor - 7, 2, 7, RED)
    s.rect(x + 29, floor - 7, 1, 7, WHITE)
    s.rect(x + 2, chest + 3, 3, floor - chest - 4, SKIN)
    s.rect(x + 2, chest + 3, 3, 4, IVORY)
    s.rect(x + 2, chest + 7, 3, 1, NAVY)
    s.rect(x + 1, floor - 2, 4, 2, SKIN)
    watch(s, x + 2, floor - 4, 3)
    s.art(x - 14, chest - 1, SIDE[::-1], SIDE_COLORS)
    s.rect(x - 10, chest - 1, 1, 10, WHITE)
    s.rect(x - 9, chest, 1, 9, RED)


def curl(s: Layer, *, left_up: bool) -> None:
    """On my feet, with one dumbbell at my shoulder and the other one down."""
    x, y = YOGA_MAT[0] + 16, YOGA_MAT[1] - 37
    for leg, foot in ((1, 0), (6, 6)):
        s.rect(x + leg, y + 26, 3, 6, SKIN)
        s.rect(x + leg, y + 30, 3, 4, WHITE)
        s.rect(x + leg, y + 31, 3, 1, RED)
        s.rect(x + foot, y + 34, 4, 1, RED)
        s.rect(x + foot, y + 35, 4, 1, WHITE)
    s.rect(x + 1, y + 22, 8, 5, SHORTS)
    for side in (1, 8):
        s.rect(x + side, y + 22, 1, 5, WHITE)
    tee(s, x, y + 11)
    head(s, x, y)
    headband(s, x, y)
    for arm, hand, up in ((-2, -4, left_up), (10, 12, not left_up)):
        s.rect(x + arm, y + 16, 2, 3, SKIN)
        if up:
            s.rect(x + hand, y + 13, 2, 6, SKIN)
        else:
            s.rect(x + arm, y + 19, 2, 3, SKIN)
        grip = (x + hand, y + 12) if up else (x + arm, y + 21)
        if arm > 0:
            watch(s, grip[0], grip[1] + (2 if up else -2), 2)
        dumbbell(s, *grip)


def dumbbell(s: Layer, x: int, y: int) -> None:
    """A dumbbell in a hand at (x, y)."""
    plates = ".cc....cc.", "ccc....ccc", "cccssssccc", "ccc....ccc", ".cc....cc."
    s.art(x - 4, y - 2, plates, {"c": CORAL, "s": GLINT})
    s.rect(x, y - 1, 2, 3, SKIN)


def yoga(room: Canvas) -> None:
    """On the mat: the downward dog, then with crossed legs and eyes shut."""
    mat(room.layer())
    dog, lotus = room.flip(16)
    downward_dog(dog)
    cross_legged(lotus)


def downward_dog(s: Layer) -> None:
    """Hands and feet on the mat, and my hips up."""
    x, y = YOGA_MAT
    slant(s, (x + 26, y - 25), (x + 39, y - 5), 4, SKIN)
    s.rect(x + 38, y - 4, 6, 3, SKIN)
    s.rect(x + 39, y - 1, 5, 1, SKIN_DARK)
    slant(s, (x + 25, y - 26), (x + 31, y - 17), 6, SHORTS)
    slant(s, (x + 23, y - 27), (x + 12, y - 15), 7, IVORY)
    slant(s, (x + 11, y - 15), (x + 4, y - 3), 3, SKIN)
    slant(s, (x + 11, y - 15), (x + 9, y - 12), 3, IVORY)
    s.rect(x + 2, y - 2, 5, 2, SKIN)
    watch(s, x + 5, y - 5, 3)
    s.art(x + 13, y - 14, HAIR_DOWN, SIDE_COLORS)
    s.rect(x + 13, y - 9, 11, 1, RED)
    s.rect(x + 13, y - 8, 11, 1, WHITE)


def cross_legged(s: Layer) -> None:
    """My hands on my knees, and my eyes shut."""
    x, y = YOGA_MAT[0] + 18, YOGA_MAT[1] - 26
    tee(s, x, y + 11)
    head(s, x, y)
    headband(s, x, y)
    shut_eyes(s, x, y)
    s.rect(x - 4, y + 22, 18, 1, SHORTS)
    s.rect(x - 5, y + 23, 20, 3, SHORTS)
    s.rect(x - 1, y + 24, 12, 2, SKIN)
    s.rect(x + 4, y + 24, 2, 1, SKIN_DARK)
    for elbow, hand in ((-2, -4), (10, 12)):
        s.rect(x + elbow, y + 16, 2, 2, SKIN)
        s.rect(x + hand, y + 17, 2, 5, SKIN)
    watch(s, x + 12, y + 20, 2)


# Where I am when I use neither the PC nor the TV.
SPOTS: dict[Activity, tuple[Draw, int, int]] = {
    Activity.SLEEP: (sleep, *BED),
    Activity.READ: (read, 0, 0),
    Activity.COFFEE: (coffee, -12, 80),
    Activity.WORKOUT: (workout, 0, 0),
    Activity.YOGA: (yoga, 0, 0),
    Activity.MUSIC: (music, *SOFA),
    Activity.FOOTBALL: (play_football, 66, 94),
}


def me(room: Canvas) -> None:
    """Me, away from the screens."""
    if room.scene.doing in SPOTS:
        room.place(*SPOTS[room.scene.doing])
