"""The record corner and the guitar."""

from .brushes import legs
from .canvas import Canvas
from .colors import INK, STEEL, TEAL, TERRACOTTA, WOOD, WOOD_DARK, WOOD_LIGHT
from .scene import Activity

SLEEVES = TERRACOTTA, "#eeeae0", TEAL, "#22292f", "#8fb0b3", "#c57f6d", "#dfe3e2"
VINYL, ARM = "#17171c", "#dcdcdc"
SPEAKER, CONE = "#202227", "#4d515a"
BODY, NECK = "#b8322e", "#6e3f24"


def record_corner(room: Canvas) -> None:
    """Records under a turntable, which spins when I listen, and a speaker."""
    s = room.layer()
    s.rect(60, 78, 30, 24, WOOD_DARK)
    s.rect(61, 79, 28, 21, "#24262b")
    s.rect(60, 78, 30, 2, WOOD_LIGHT)
    s.rect(61, 89, 28, 1, WOOD)
    for n in range(26):
        s.rect(62 + n, 81 + n % 3 % 2, 1, 8 - n % 3 % 2, SLEEVES[n * 5 % 7])
        s.rect(62 + n, 91 + n % 4 % 2, 1, 9 - n % 4 % 2, SLEEVES[(n * 3 + 2) % 7])
    s.rect(62, 74, 22, 4, "#f0efec")
    s.disc(71, 73, 8, 2, VINYL)
    s.disc(71, 73, 2, 0.6, "#c8202a")
    s.rect(81, 69, 1, 5, ARM)
    s.rect(78, 70, 3, 1, ARM)
    if room.scene.doing is Activity.MUSIC:
        for shine, x in zip(room.flip(0.6), (65, 75), strict=True):
            shine.rect(x, 73, 3, 1, "#5a5a68")
    s = room.layer()
    s.rect(92, 82, 10, 20, SPEAKER)
    s.disc(96.5, 86, 2, 2, CONE)
    s.disc(96.5, 94, 3.5, 3.5, CONE)
    s.disc(96.5, 94, 1.5, 1.5, SPEAKER)
    s = room.layer()
    s.rect(92, 82, 10, 1, CONE)
    legs(s, (60, 88), 102, 2)


def guitar(room: Canvas) -> None:
    """A red electric guitar on its stand."""
    s = room.layer()
    x = 147
    s.rect(x, 152, 2, 20, NECK)
    s.rect(x - 1, 149, 4, 4, INK)
    s.disc(x + 1, 174, 4, 3.4, BODY)
    s.disc(x + 1, 180, 5.4, 4.4, BODY)
    s.disc(x, 179, 3, 2.4, "#d2564a")
    s.rect(x - 1, 173, 4, 6, "#f1e9db")
    s.rect(x - 1, 176, 4, 1, INK)
    s.rect(x - 1, 181, 4, 1, INK)
    s.rect(x + 1, 152, 1, 29, "#e4e4e4")
    s.rect(x - 4, 185, 11, 1, STEEL)
    room.cast(s)
