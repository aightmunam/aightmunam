"""The small things that come and go."""

import unittest

from room.canvas import Canvas, Draw
from room.live import Commit, Live, Weather
from room.lounge import book_pile
from room.me import BLAZER, HOODIE, outfit
from room.umbrella import umbrella

from .test_scene import at


def size(thing: Draw, time: str, live: Live | None = None) -> int:
    """How many pixels one thing takes at one time."""
    room = Canvas(at(time, live))
    thing(room)
    return sum(len(layer.cells) for layer in room.layers)


class DetailsTest(unittest.TestCase):
    """The details follow the day and the weather."""

    def test_hoodie_only_for_late_night_coding(self) -> None:
        for time, expected in (("2026-12-30T23:30", HOODIE), ("2026-12-31T23:30", BLAZER)):
            with self.subTest(time=time):
                live = Live((Commit("loft", "Fix", at(time).now),))
                self.assertIs(outfit(at(time, live)), expected)

    def test_book_pile_grows_through_the_month(self) -> None:
        days = (1, 3, 4, 16, 28, 31)
        first, third, fourth, half, late, last = (
            size(book_pile, f"2026-07-{day:02}T12:00") for day in days
        )
        self.assertEqual(first, third)
        self.assertLess(third, fourth)
        self.assertLess(fourth, half)
        self.assertLess(half, late)
        self.assertEqual(late, last)
        self.assertEqual(size(book_pile, "2026-08-01T12:00"), first)

    def test_umbrella_only_in_the_rain(self) -> None:
        for weather in Weather:
            with self.subTest(weather=weather):
                shown = size(umbrella, "2026-06-08T12:00", Live(weather=weather)) > 0
                self.assertIs(shown, weather in {Weather.RAIN, Weather.STORM})
