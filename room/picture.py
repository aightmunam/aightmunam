"""The whole picture: the city, the loft and me, written as one SVG."""

from .bookcase import bookcase
from .canvas import Canvas
from .city import city, flash, sky
from .kitchen import kitchen
from .lamps import (
    arc_lamp,
    candles,
    globes,
    paper_lamp,
    reading_lamp,
    small_lamps,
)
from .layer import Layer
from .loft import curtain, rail, shell, stair
from .lounge import barcelona_chair, beanbag, book_pile, sofa, spare_ball, table
from .me import at_desk, at_tv, me
from .mirrors import round_mirror, tall_mirror
from .motion import CSS
from .music import guitar, record_corner
from .pixels import SCALE, H, W, blocks, box_path, path
from .plan import BEANBAG, BED, DESK, SOFA, TV
from .plants import kitchen_pothos, monstera, olive_tree, snake_plant, streak_plant, window_pothos
from .scene import Scene
from .shoes import shoe_ledge, shoe_rack
from .tv import tv
from .umbrella import umbrella
from .upstairs import MONITOR, bed, chair, desk
from .wall_art import (
    flag,
    football_shirt,
    frames,
    lahore_clock,
    rocket_print,
    star_wars_print,
    tool_canvas,
    truck_art,
    zeppelin_print,
)


def furnish(room: Canvas) -> None:
    """Everything in the loft, from back to front."""
    scene = room.scene
    curtain(room)
    kitchen(room)
    streak_plant(room)
    truck_art(room)
    frames(room)
    room.place(zeppelin_print, -13, -9)
    room.place(rocket_print, -179, 28)
    room.place(star_wars_print, 129, 57)
    room.place(flag, 6, 98)
    room.place(lahore_clock, 6, 97)
    room.place(football_shirt, -111, 98)
    shoe_ledge(room)
    tool_canvas(room)
    round_mirror(room)
    globes(room)
    room.place(bed, *BED)
    tall_mirror(room)
    room.place(bookcase, -9, -10)
    room.place(desk, *DESK)
    if scene.at_desk:
        room.place(at_desk, *DESK)
    room.place(chair, *DESK)
    rail(room)
    room.place(record_corner, 36, 82)
    guitar(room)
    small_lamps(room)
    shoe_rack(room)
    stair(room)
    umbrella(room)
    window_pothos(room)
    kitchen_pothos(room)
    arc_lamp(room)
    paper_lamp(room)
    room.place(sofa, *SOFA)
    olive_tree(room)
    barcelona_chair(room)
    book_pile(room)
    reading_lamp(room)
    room.place(tv, *TV)
    room.place(beanbag, *BEANBAG)
    if scene.at_tv:
        room.place(at_tv, *BEANBAG)
    spare_ball(room)
    table(room)
    candles(room)
    monstera(room)
    snake_plant(room)
    me(room)


def draw(scene: Scene) -> str:
    """The SVG of one moment."""
    room = Canvas(scene)
    city(room)
    shell(room)
    furnish(room)
    flash(room)
    w, h = W * SCALE, H * SCALE
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" shape-rendering="crispEdges">'
        f"<title>My room at {scene.now:%H:%M} in Berlin</title><style>{CSS}</style>"
        f'<clipPath id="monitor"><path d="{box_path(*MONITOR)}"/></clipPath>'
        f'<path fill="{sky(scene)[2]}" d="M0 0h{w}v{h}H0z"/>'
        f"{''.join(group(room, layer) for layer in room.layers)}</svg>\n"
    )


def group(room: Canvas, layer: Layer) -> str:
    """The SVG of one layer."""
    dx, dy = layer.offset
    pixels = {
        (x, y): color if glow else room.shade(layer, x, y, color)
        for (x, y), (color, glow) in layer.cells.items()
    }
    drawn = path(blocks(pixels)) + layer.raw
    if layer.motion or layer.style:
        motion = f' class="{layer.motion}"' if layer.motion else ""
        style = f' style="{layer.style}"' if layer.style else ""
        drawn = f"<g{motion}{style}>{drawn}</g>"
    if layer.clip:
        drawn = f'<g clip-path="url(#{layer.clip})">{drawn}</g>'
    if dx or dy:
        drawn = f'<g transform="translate({dx * SCALE} {dy * SCALE})">{drawn}</g>'
    if not room.scene.dark or layer.motion or layer.style or layer.shell or layer.raw:
        return drawn
    # Lamp light cuts one surface into many small shapes, and scaling leaves seams between them.
    # One larger shape under each surface keeps whatever is behind it out of the seams.
    plain = {spot: color for spot, (color, glow) in layer.cells.items() if not glow}
    under = (
        (x + dx, y + dy, w, h, room.shade(layer, x + w // 2, y + h // 2, color))
        for x, y, w, h, color in blocks(plain, 12)
        if w * h >= 6
    )
    return path(under) + drawn
