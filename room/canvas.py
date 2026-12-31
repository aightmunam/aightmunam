"""The stack of layers that every part of the picture draws on."""

from collections.abc import Callable

from .colors import WARM, WHITE, mix
from .layer import Layer
from .light import Lighting
from .motion import Motion
from .pixels import DECK_FLOOR, LOFT_FLOOR, Point
from .scene import Scene

type Draw = Callable[[Canvas], None]

LED_LIT, LED_OFF = mix(WARM, WHITE, 0.35), "#efe9df"


class Canvas:
    """The layers of one scene, from back to front."""

    def __init__(self, scene: Scene) -> None:
        """Start with no layers."""
        self.scene = scene
        self.lighting = Lighting(scene)
        self.layers: list[Layer] = []
        self.depth: dict[Point, float] = {}  # Share of the light on each wall and floor pixel.
        self.shadow: set[Point] = set()  # Floor pixels in the shadow of a thing.
        self._offset: Point = (0, 0)

    def layer(
        self,
        motion: Motion | None = None,
        style: str = "",
        *,
        delay: float | None = None,
        glow: bool = False,
    ) -> Layer:
        """Put a new layer on top. `delay` starts its animation that many seconds in."""
        if delay is not None:
            style = f"{style};".lstrip(";") + f"animation-delay:-{delay}s"
        self.layers.append(Layer(motion, style, glow=glow, offset=self._offset))
        return self.layers[-1]

    def flip(self, seconds: float, *, glow: bool = False) -> tuple[Layer, Layer]:
        """Two layers that swap, for a two-frame animation."""
        style = f"animation-duration:{seconds}s"
        return (
            self.layer(Motion.FIRST, style, glow=glow),
            self.layer(Motion.SECOND, style, glow=glow),
        )

    def slide(self, distance: int, seconds: int, steps: int) -> Layer:
        """A glowing layer that moves right by `distance` SVG units, again and again."""
        return self.layer(
            Motion.RUN,
            f"--d:{distance}px;animation-duration:{seconds}s;"
            f"animation-timing-function:steps({steps})",
            glow=True,
        )

    def place(self, draw: Draw, dx: int, dy: int) -> None:
        """Draw something in its own coordinates, moved by (dx, dy)."""
        self._offset = (dx, dy)
        draw(self)
        self._offset = (0, 0)

    def led(self, s: Layer, x: int, y: int, w: int, h: int) -> None:
        """Draw an LED strip, lit with the lamps."""
        on = self.scene.lamps_on
        s.rect(x, y, w, h, LED_LIT if on else LED_OFF, glow=on)

    def cast(self, layer: Layer) -> None:
        """Let a layer throw a short shadow on the floors."""
        dx, dy = layer.offset
        for x, y in layer.cells:
            for q in (1, 2):
                spot = (x + dx + q, y + dy + 1)
                if DECK_FLOOR <= spot[1] < DECK_FLOOR + 12 or spot[1] >= LOFT_FLOOR:
                    self.shadow.add(spot)

    def shade(self, layer: Layer, x: int, y: int, color: str) -> str:
        """The color of a pixel of `layer` in the light of the scene."""
        dx, dy = layer.offset
        spot = (x + dx, y + dy)
        depth = None
        if layer.shell:
            depth = self.depth.get(spot, 1) * (0.84 if spot in self.shadow else 1)
        return self.lighting.shade(*spot, color, depth)
