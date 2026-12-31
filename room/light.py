"""The light in the loft: where it comes from and what it does to a color."""

import math
from typing import NamedTuple

from .colors import NEON, WARM, rgb
from .pixels import LOFT_FLOOR
from .plan import DOMES, GLOBES, MOON_LAMP, PAPER_LAMP, ROUND_MIRROR, WALL_LIGHTS
from .scene import Activity, Phase, Scene


class Lamp(NamedTuple):
    """A lit box. The light fades to nothing `reach` pixels outside it."""

    left: int
    top: int
    right: int
    bottom: int
    reach: int
    color: str
    strength: float


ALWAYS = (
    Lamp(76, 46, 90, 90, 26, NEON, 0.62),  # Tall mirror.
    Lamp(133, 159, 133, 159, 24, "#ff7a3c", 0.75),  # Salt lamp.
    Lamp(*MOON_LAMP, *MOON_LAMP, 30, "#ffe0b0", 0.7),  # Moon lamp.
)
AWAKE = (
    Lamp(12, 9, 180, 9, 22, WARM, 0.3),  # Upper ceiling strip.
    Lamp(21, 68, 21, 68, 34, WARM, 0.8),  # Bedside lamp.
    Lamp(154, 24, 182, 92, 12, WARM, 0.4),  # Bookcase.
    Lamp(12, 107, 180, 107, 30, WARM, 0.42),  # Lower ceiling strip.
    Lamp(16, 146, 84, 146, 14, WARM, 0.5),  # Kitchen counter.
    Lamp(240, 146, 264, 200, 54, WARM, 0.75),  # Arc lamp.
    Lamp(DOMES[0], 128, DOMES[-1], 128, 26, WARM, 0.55),  # Domes over the island.
    Lamp(290, 12, 342, 40, 52, WARM, 0.5),  # Picture light.
    Lamp(296, 176, 340, 176, 16, WARM, 0.6),  # Under the TV bench.
    Lamp(16, 183, 88, 184, 12, WARM, 0.6),  # Under the kitchen.
    *(Lamp(x + 1, 112, x + 1, 130, 17, WARM, 0.6) for x in WALL_LIGHTS),
    Lamp(PAPER_LAMP, 134, PAPER_LAMP, 170, 34, WARM, 0.8),  # Paper lamp.
    Lamp(294, 123, 342, 152, 15, "#ff8a4a", 0.75),  # Behind the TV.
    Lamp(319, 157, 319, 157, 26, "#ff8a3c", 0.85),  # Mushroom lamp.
    *(
        Lamp(x, y, x, y, reach, WARM, strength)
        for (x, y, _), (reach, strength) in zip(
            GLOBES, ((20, 0.5), (24, 0.55), (18, 0.45)), strict=True
        )
    ),
    Lamp(190, 196, 194, 198, 24, "#ff9a45", 0.8),  # Candles.
    Lamp(204, 199, 278, 199, 10, WARM, 0.6),  # Under the sofa.
    Lamp(160, 146, 180, 176, 9, WARM, 0.4),  # Shoe rack.
    Lamp(292, 108, 340, 108, 14, WARM, 0.6),  # Shoe ledge.
    Lamp(*ROUND_MIRROR, *ROUND_MIRROR, 17, WARM, 0.5),  # Round mirror.
    Lamp(95, 69, 151, 69, 16, "#b06bff", 0.6),  # Strip under the desk.
    Lamp(12, 92, 68, 92, 9, WARM, 0.6),  # Under the bed.
)
PC = Lamp(100, 40, 138, 64, 34, "#6fc3ff", 0.5)
TV = Lamp(296, 126, 340, 150, 44, "#6fdca8", 0.6)
TV_IDLE = Lamp(296, 126, 340, 150, 24, "#8f7bd8", 0.3)
READING = Lamp(*MOON_LAMP, *MOON_LAMP, 50, WARM, 0.4)  # Turned up, beside the chair.

# How bright red, green and blue are where no lamp reaches.
AMBIENT = {
    Phase.DAY: (1, 1, 1),
    Phase.LOW_SUN: (0.97, 0.92, 0.9),
    Phase.SUNSET: (0.54, 0.47, 0.53),
    Phase.DUSK: (0.54, 0.47, 0.53),
    Phase.NIGHT: (0.43, 0.39, 0.47),
}
ASLEEP = (0.3, 0.33, 0.5)
BRIGHT = 1.04  # Light above this level is pressed down.


def lit_lamps(scene: Scene) -> tuple[Lamp, ...]:
    """The lamps that burn now."""
    if not scene.dark:
        return ()
    if not scene.awake:
        return ALWAYS
    pc = (PC,) if scene.at_desk else ()
    reading = (READING,) if scene.doing is Activity.READ else ()
    return (*ALWAYS, *AWAKE, *pc, TV if scene.at_tv else TV_IDLE, *reading)


class Lighting:
    """The light of one scene."""

    def __init__(self, scene: Scene) -> None:
        """Work out which lamps are on."""
        self.lamps = lit_lamps(scene)
        self.ambient = ASLEEP if scene.dark and not scene.awake else AMBIENT[scene.phase]

    def shade(self, x: int, y: int, color: str, depth: float | None = None) -> str:
        """The color of a pixel in the light that reaches it.

        Walls and floors pass `depth`, the share of the light that gets to them.
        """
        level: list[float] = list(self.ambient)
        haze = [0.0, 0.0, 0.0]
        for left, top, right, bottom, reach, tint, strength in self.lamps:
            away = math.hypot(max(left - x, 0, x - right), max(top - y, 0, y - bottom))
            near = 1 - away / reach
            if near > 0:
                near = math.ceil(near * 10) / 10 * strength
                for i, value in enumerate(rgb(tint)):
                    level[i] += near * value / 255
                    haze[i] += near * value * 0.08
        if depth is not None and y >= LOFT_FLOOR:  # The floor is polished.
            haze = [v * 3.2 for v in haze]
        most = max(level)
        if most > BRIGHT:
            level = [v * (BRIGHT + (most - BRIGHT) * 0.25) / most for v in level]
        if depth is not None:
            level = [v * depth for v in level]
        channels = zip(rgb(color), level, haze, strict=True)
        return "#" + "".join(f"{min(255, round(c * min(v, 1.2) + a)):02x}" for c, v, a in channels)
