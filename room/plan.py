"""Where things stand, for things that more than one module has to find."""

from .pixels import Point

# How far each piece of furniture is moved from the place where it is drawn.
BED: Point = (12, -10)
DESK: Point = (-11, -10)
SOFA: Point = (100, 94)
TV: Point = (103, 74)
BEANBAG: Point = (103, 88)

# Each lamp is drawn in one module, and `light` lights the room from the same place.
GLOBES = (246, 40, 5), (259, 56, 7), (266, 30, 4)  # Middle and radius.
WALL_LIGHTS = 94, 153  # Left edges.
DOMES = 36, 58  # Middles of the lamps over the kitchen island.
MOON_LAMP: Point = (134, 192)
PAPER_LAMP = 271  # Middle.
CHAIR: Point = (152, 184)  # Top left of its back.
READING_LAMP: Point = (177, 183)  # Middle of the light under its shade.
YOGA_MAT: Point = (14, 209)  # Top left.
ROUND_MIRROR: Point = (332, 79)
