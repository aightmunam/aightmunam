"""What the room learns from the web, and what it does when the web fails."""

import unittest
from datetime import timedelta

from room.live import Live, Weather, load

from .web import NOW, Reply, commit, match, sky, web


class LoadTest(unittest.TestCase):
    """`load` reads every source and survives each of them."""

    def setUp(self) -> None:
        """Hide the warnings that a dead source writes."""
        self.enterContext(self.assertLogs(level="WARNING"))

    def test_every_source_down(self) -> None:
        with web():
            self.assertEqual(load(), Live())

    def test_one_dead_source_leaves_the_others(self) -> None:
        with web(weather=sky(61)):
            self.assertEqual(load(), Live(weather=Weather.RAIN))

    def test_strange_replies(self) -> None:
        replies: list[Reply] = [{}, {"items": None}, {"items": [{}]}, {"items": [None]}]
        for reply in replies:
            with self.subTest(reply=reply), web(github=reply):
                self.assertEqual(load().commits, ())

    def test_private_commits_stay_private(self) -> None:
        hits = [commit("secret", "hush", private=True), commit("open", "hello")]
        with web(github={"items": hits}):
            self.assertEqual([found.repo for found in load().commits], ["open"])

    def test_only_commits_in_my_own_repos(self) -> None:
        # Anyone can write my name into a commit of their own.
        hits = [commit("forged", "spam", owner="stranger"), commit("mine", "hello")]
        with web(github={"items": hits}):
            self.assertEqual([found.repo for found in load().commits], ["mine"])

    def test_no_commits_from_the_future(self) -> None:
        hits = [commit("r", "later", when=NOW + timedelta(days=9)), commit("r", "now")]
        with web(github={"items": hits}):
            self.assertEqual([found.message for found in load().commits], ["now"])

    def test_five_newest_commits(self) -> None:
        with web(github={"items": [commit("r", str(n)) for n in range(8)]}):
            self.assertEqual([found.message for found in load().commits], list("01234"))

    def test_commit_shows_only_its_subject(self) -> None:
        with web(github={"items": [commit("r", "Add rain\n\nLong body")]}):
            self.assertEqual(load().commits[0].message, "Add rain")

    def test_weather_codes(self) -> None:
        # WMO: 0 clear, 2 partly cloudy, 3 overcast, 45 fog, 51 drizzle, 71 snow, 80 rain showers,
        # 86 snow showers, 95 thunderstorm.
        codes = {
            Weather.CLEAR: (0, 2),
            Weather.CLOUDY: (3, 45, 48),
            Weather.RAIN: (51, 65, 67, 80, 82, 95, 99),
            Weather.SNOW: (71, 75, 77, 85, 86),
        }
        for weather, numbers in codes.items():
            for code in numbers:
                with self.subTest(code=code), web(weather=sky(code)):
                    self.assertIs(load().weather, weather)

    def test_match_lasts_two_hours(self) -> None:
        for minutes, on in ((-5, False), (5, True), (115, True), (125, False)):
            with (
                self.subTest(minutes=minutes),
                web(next_match=match("events", timedelta(minutes=minutes))),
            ):
                self.assertIs(load().match_on, on)

    def test_match_that_moved_to_the_results(self) -> None:
        with web(next_match={"events": None}, last_match=match("results", timedelta(minutes=30))):
            self.assertTrue(load().match_on)

    def test_no_match_planned(self) -> None:
        with web(next_match={"events": None}, last_match={"results": None}):
            self.assertFalse(load().match_on)
