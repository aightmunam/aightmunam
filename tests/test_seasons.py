"""What the season changes: the trees, the roofs and my clothes."""

import unittest

from room.city import Town
from room.live import Live, Weather
from room.me import BLAZER, DRAPED, KNIT, outfit
from room.picture import draw
from room.scene import Season

from .test_room import motions
from .test_scene import at


class SeasonsTest(unittest.TestCase):
    """The four seasons in Berlin."""

    def test_first_and_last_day(self) -> None:
        for first, last, season in (
            ("2026-12-01", "2027-02-28", Season.WINTER),
            ("2026-03-01", "2026-05-31", Season.SPRING),
            ("2026-06-01", "2026-08-31", Season.SUMMER),
            ("2026-09-01", "2026-11-30", Season.AUTUMN),
        ):
            for day in (first, last):
                with self.subTest(day=day):
                    self.assertIs(at(f"{day}T12:00").season, season)

    def test_leaves_fall_only_in_autumn(self) -> None:
        for month, fall in (("01", False), ("04", False), ("07", False), ("10", True)):
            with self.subTest(month=month):
                self.assertIs("leaf" in motions(draw(at(f"2026-{month}-14T10:00"))), fall)

    def test_snow_lies_in_winter_and_when_it_snows(self) -> None:
        self.assertTrue(Town.at(at("2026-01-14T10:00")).snow)
        self.assertFalse(Town.at(at("2026-04-14T10:00")).snow)
        self.assertTrue(Town.at(at("2026-04-14T10:00", Live(weather=Weather.SNOW))).snow)

    def test_clothes_fit_the_day_and_the_season(self) -> None:
        for day, clothes in (
            ("2026-01-14", BLAZER),
            ("2026-01-17", KNIT),
            ("2026-07-14", DRAPED),
            ("2026-07-18", DRAPED),
        ):
            with self.subTest(day=day):
                self.assertIs(outfit(at(f"{day}T10:00")), clothes)

    def test_clothes_have_whole_rows(self) -> None:
        for clothes in (BLAZER, KNIT, DRAPED):
            self.assertEqual({len(row) for row in clothes.front}, {10})
            self.assertEqual({len(row) for row in clothes.back}, {16})
