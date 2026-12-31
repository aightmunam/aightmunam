"""What I do and how light it is at a given Berlin time."""

import unittest
from datetime import datetime, timedelta

from room.live import Commit, Live, Score, Weather
from room.scene import BERLIN, Activity, Party, Phase, Scene, moon_age


def at(text: str, live: Live | None = None) -> Scene:
    """The scene at one Berlin time."""
    return Scene(datetime.fromisoformat(text).replace(tzinfo=BERLIN), live or Live())


class SceneTest(unittest.TestCase):
    """The plan of the day, and the light."""

    def test_plan(self) -> None:
        plan = {
            "2026-06-08T06:59": Activity.SLEEP,  # A Monday.
            "2026-06-08T07:00": Activity.COFFEE,
            "2026-06-08T08:00": Activity.WORKOUT,
            "2026-06-08T09:00": Activity.CODE,
            "2026-06-08T18:00": Activity.MUSIC,
            "2026-06-08T20:30": Activity.CONSOLE,
            "2026-06-08T23:59": Activity.SLEEP,
            "2026-06-06T08:59": Activity.SLEEP,  # A Saturday.
            "2026-06-06T09:00": Activity.COFFEE,
            "2026-06-06T10:00": Activity.YOGA,
            "2026-06-07T23:00": Activity.READ,
        }
        for time, doing in plan.items():
            with self.subTest(time=time):
                self.assertIs(at(time).doing, doing)

    def test_a_match_beats_the_plan(self) -> None:
        self.assertIs(
            at("2026-06-08T10:00", Live(playing=Score("Barcelona", "Getafe"))).doing, Activity.MATCH
        )

    def test_new_year_night(self) -> None:
        for time, party in (
            ("2026-12-31T17:59", False),
            ("2026-12-31T18:00", True),
            ("2027-01-01T02:59", True),
            ("2027-01-01T03:00", False),
        ):
            with self.subTest(time=time):
                self.assertIs(at(time).party is Party.NEW_YEAR, party)

    def test_i_stay_up_on_new_year(self) -> None:
        self.assertTrue(at("2027-01-01T00:30").awake)
        self.assertFalse(at("2027-01-01T03:00").awake)

    def test_a_new_commit_keeps_me_up(self) -> None:
        def night(time: str, minutes: int, playing: Score | None = None) -> Activity:
            when = at(time).now - timedelta(minutes=minutes)
            return at(time, Live((Commit("loft", "Fix", when),), playing=playing)).doing

        self.assertIs(night("2026-06-09T01:30", 20), Activity.CODE)
        self.assertIs(night("2026-06-09T01:30", 90), Activity.SLEEP)
        self.assertIs(night("2026-06-08T12:30", 20), at("2026-06-08T12:30").doing)
        self.assertIs(night("2027-01-01T00:30", 20), Activity.MUSIC)
        self.assertIs(night("2026-06-09T01:30", 20, Score("Barcelona", "Getafe")), Activity.MATCH)

    def test_chai_in_the_late_afternoon(self) -> None:
        for time, tea in (("15:59", False), ("16:00", True), ("17:59", True), ("18:00", False)):
            with self.subTest(time=time):
                self.assertIs(at(f"2026-06-08T{time}").tea_time, tea)

    def test_snow_needs_boots_but_no_umbrella(self) -> None:
        for weather, raining, wet in (
            (Weather.RAIN, True, True),
            (Weather.STORM, True, True),
            (Weather.SNOW, False, True),
            (Weather.CLOUDY, False, False),
        ):
            with self.subTest(weather=weather):
                scene = at("2026-06-08T12:00", Live(weather=weather))
                self.assertEqual((scene.raining, scene.wet), (raining, wet))

    def test_light_follows_the_season(self) -> None:
        self.assertIs(at("2026-06-20T20:30").phase, Phase.LOW_SUN)
        self.assertIs(at("2026-12-20T21:00").phase, Phase.NIGHT)
        self.assertIs(at("2026-06-20T13:00").phase, Phase.DAY)

    def test_moon_at_known_eclipses(self) -> None:
        # The sun is eclipsed only at new moon, and the moon only at full moon.
        for time, age in (
            ("2026-08-12T19:46", 0),
            ("2027-08-02T12:07", 0),
            ("2026-03-03T12:34", 0.5),
            ("2026-08-28T06:13", 0.5),
        ):
            with self.subTest(time=time):
                off = (moon_age(at(time).now) - age + 0.5) % 1 - 0.5
                self.assertLess(abs(off), 0.03)

    def test_lamps_are_off_while_i_sleep(self) -> None:
        self.assertTrue(at("2026-12-07T19:00").lamps_on)
        self.assertFalse(at("2026-12-07T03:00").lamps_on)
