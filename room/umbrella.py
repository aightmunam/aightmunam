"""The umbrella on the stairs."""

from .canvas import Canvas
from .colors import LEATHER_DARK, STEEL

YELLOW, FOLD, WET, PUDDLE = "#f2b632", "#c98a1c", "#8fc4e8", "#5f8fb0"
CLOSED = (
    ".ll..",
    "l..l.",
    "...l.",
    "..yl.",
    ".yyfy",
    ".yyfy",
    ".yyfy",
    ".yyfy",
    ".yyfy",
    ".yyfy",
    ".yyfy",
    ".yyfy",
    ".yyfy",
    ".yyfy",
    "..yf.",
    "..yf.",
    "..yf.",
    "..yf.",
    "..yf.",
    "...s.",
    "...s.",
)


def umbrella(room: Canvas) -> None:
    """It hangs on the stairs and drips while it rains in Berlin."""
    if not room.scene.raining:
        return
    x, y = 190, 160
    s = room.layer()
    s.rect(x + 1, y + 26, 6, 1, WET)
    s.rect(x, y + 27, 9, 1, PUDDLE)
    s.art(x, y, CLOSED, {"l": LEATHER_DARK, "y": YELLOW, "f": FOLD, "s": STEEL})
    for drop, fallen in zip(room.flip(1.4), (0, 3), strict=True):
        drop.rect(x + 3, y + 21 + fallen, 1, 2, WET)
