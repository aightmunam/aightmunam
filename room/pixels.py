"""The pixel grid: its size, its small font, and how pixels become SVG paths."""

import math
from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping
from typing import Final

type Point = tuple[int, int]
type Box = tuple[int, int, int, int]  # x, y, width, height
type Shape = tuple[int, int, int, int, str]  # A box and its color.

W, H, SCALE = 352, 216, 4  # Canvas in pixels, and the size of one pixel in the SVG.

# The loft in pixels.
GLASS_LEFT, GLASS_RIGHT = 10, 286  # Glass front.
DECK_END = 184  # Right end of the upper floor.
DECK_CEILING, DECK_FLOOR = 8, 84  # Back wall of the upper storey, top and bottom.
LOFT_CEILING, LOFT_FLOOR = 106, 178  # The same for the lower storey.

# 3x5 pixel font: each digit is one row of three pixels.
GLYPHS: Final = {
    char: "".join(f"{int(row):03b}" for row in rows)
    for char, rows in {
        "A": "25755",
        "B": "65656",
        "C": "34443",
        "D": "65556",
        "E": "74647",
        "F": "74644",
        "G": "34553",
        "H": "55755",
        "I": "72227",
        "J": "11152",
        "K": "55655",
        "L": "44447",
        "M": "57755",
        "N": "65555",
        "O": "75557",
        "P": "75744",
        "Q": "75571",
        "R": "65655",
        "S": "34216",
        "T": "72222",
        "U": "55557",
        "V": "55552",
        "W": "55775",
        "X": "55255",
        "Y": "55222",
        "Z": "71247",
        "0": "75557",
        "1": "26227",
        "2": "61247",
        "3": "71317",
        "4": "55711",
        "5": "74616",
        "6": "34757",
        "7": "71122",
        "8": "75757",
        "9": "75716",
        ".": "00002",
        ",": "00024",
        ":": "02020",
        "-": "00700",
        "_": "00007",
        "/": "11244",
        "(": "12221",
        ")": "42224",
        "'": "22000",
        "!": "22202",
        "+": "02720",
        "#": "57575",
        "&": "25356",
        "=": "07070",
        "?": "71202",
        '"': "55000",
        "`": "42000",
        ">": "42124",
        "<": "12421",
        "@": "75747",
    }.items()
}


def glyph(char: str) -> Iterator[Point]:
    """The pixels of one character. A character that the font does not have is blank."""
    for k, bit in enumerate(GLYPHS.get(char, "")):
        if bit == "1":
            yield k % 3, k // 3


def blocks(cells: Mapping[Point, str], limit: float = math.inf) -> Iterator[Shape]:
    """Cover the cells with rectangles of one color, at most `limit` wide and high."""
    left = dict(cells)
    for x, y in sorted(left, key=lambda cell: (cell[1], cell[0])):
        color = left.get((x, y))
        if color is None:
            continue
        w = h = 1
        while w < limit and left.get((x + w, y)) == color:
            w += 1
        while h < limit and all(left.get((x + i, y + h)) == color for i in range(w)):
            h += 1
        for j in range(h):
            for i in range(w):
                del left[x + i, y + j]
        yield x, y, w, h, color


def box_path(x: int, y: int, w: int, h: int) -> str:
    """SVG path data for a box of pixels."""
    return f"M{x * SCALE} {y * SCALE}h{w * SCALE}v{h * SCALE}h-{w * SCALE}z"


def fill(strokes: Iterable[tuple[str, str]]) -> str:
    """One SVG path per color, from (color, path data) pairs."""
    found: defaultdict[str, list[str]] = defaultdict(list)
    for color, data in strokes:
        found[color].append(data)
    return "".join(f'<path fill="{color}" d="{"".join(data)}"/>' for color, data in found.items())


def path(shapes: Iterable[Shape]) -> str:
    """One SVG path per color, from shapes."""
    return fill((color, box_path(x, y, w, h)) for x, y, w, h, color in shapes)
