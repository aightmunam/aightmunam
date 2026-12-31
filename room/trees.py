"""The trees at the river. They blossom, turn green, turn orange and go bare."""

from .canvas import Canvas
from .colors import mix
from .motion import Motion
from .scene import Season

BARK = "#5b4336"
GROUND = 157  # The top of the railway bridge, which hides the roots.
TREES = (202, 154), (224, 151), (241, 155), (261, 152)  # Middle and lower edge of each crown.
CROWN = (  # "o" is in the light, "#" is the leaf, "-" is in the shadow.
    "...ooo##...",
    "..ooo####..",
    ".oo##oo###.",
    "ooo#oo###-#",
    "oo###o##-##",
    "o##o####--#",
    ".####-###-.",
    "..##--#--..",
)
BRANCHES = (  # "*" is snow.
    ".*...*...*.",
    ".#*..#..*#.",
    "*.#*.#.*#.*",
    "##.#.#.#.##",
    "..#.#.#.#..",
    "...##.##...",
    "....###....",
    ".....#.....",
)
LEAVES = {  # The light, the leaf and the shadow. One or more kinds of tree.
    Season.SPRING: (("#fbd3df", "#f0a6bd", "#cf7f9b"), ("#c4dc7c", "#93bd58", "#6d9743")),
    Season.SUMMER: (("#7fb657", "#548f41", "#3b6d35"),),
    Season.AUTUMN: (
        ("#f7b648", "#e8862e", "#b95a22"),
        ("#e8744a", "#c4472c", "#8f2f22"),
        ("#fbdc6a", "#e9b93a", "#bd8a28"),
    ),
}


def trees(room: Canvas, near: str, snow: str) -> None:
    """The trees, tinted with the color of the closest shapes."""
    season = room.scene.season
    tint = 0.55 if room.scene.dark else 0.12
    s = room.layer(glow=True)
    for n, (x, low) in enumerate(TREES):
        left, top = x - 5, low - len(CROWN)
        bark = mix(BARK, near, tint)
        s.rect(x, low, 1, GROUND - low, bark)
        if season not in LEAVES:
            s.art(left, top, BRANCHES, {"#": bark, "*": snow})
            continue
        kinds = LEAVES[season]
        light, leaf, shadow = (mix(color, near, tint) for color in kinds[n % len(kinds)])
        s.art(left, top, CROWN, {"o": light, "#": leaf, "-": shadow})
        if season is Season.AUTUMN:
            for k in range(2):
                falling = room.layer(Motion.LEAF, delay=n * 1.1 + k * 2.6, glow=True)
                falling.dot(x - 3 + k * 5, low - 2, light)
