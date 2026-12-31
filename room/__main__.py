"""Draw my loft as an animated pixel-art SVG for the current time in Berlin.

python3 -m room room.svg                                    now
python3 -m room room.svg 2026-06-20T21:30                   any other Berlin time
python3 -m room room.svg 2026-06-20T21:30 --weather rain    in other weather
python3 -m room room.svg 2026-06-20T21:30 --match           while Barcelona play
"""

import argparse
from collections.abc import Sequence
from dataclasses import replace
from datetime import datetime
from pathlib import Path

from .live import Score, Weather, load
from .picture import draw
from .scene import BERLIN, Scene

PREVIEW = Score("Barcelona", "Real Madrid", (2, 1), "74'")  # Made up, for `--match`.


def moment(text: str) -> datetime:
    """Read a Berlin time from the command line."""
    return datetime.fromisoformat(text).replace(tzinfo=BERLIN)


def main(argv: Sequence[str] | None = None) -> None:
    """Draw one picture."""
    parser = argparse.ArgumentParser(prog="room", description="Draw my loft as an SVG.")
    parser.add_argument("target", type=Path)
    parser.add_argument("time", type=moment, nargs="?", help="a Berlin time to preview")
    parser.add_argument(
        "--weather", type=Weather, choices=list(Weather), help="preview this weather"
    )
    parser.add_argument("--match", action="store_true", help="preview a Barcelona match")
    args = parser.parse_args(argv)
    if not args.time and (args.weather or args.match):
        parser.error("--weather and --match need a time")
    live = load()
    if args.time:
        playing = PREVIEW if args.match else None
        live = replace(live, weather=args.weather or Weather.CLEAR, playing=playing)
    scene = Scene(args.time or datetime.now(BERLIN), live)
    args.target.write_text(draw(scene), encoding="utf-8")


if __name__ == "__main__":
    main()
