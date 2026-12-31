"""What the room learns from the web, and what it does when the web fails."""

import unittest
from datetime import timedelta

from room.live import Day, Live, Score, Weather, load

from .web import NOW, Reply, commit, match, score, sky, web, year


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

    def test_activity_keeps_the_order_of_the_days(self) -> None:
        with web(activity=year(["NONE", "FOURTH_QUARTILE"], ["FIRST_QUARTILE"], today=9)):
            self.assertEqual(load().weeks, ((Day(0, 0), Day(4, 0)), (Day(1, 9),)))

    def test_streak(self) -> None:
        busy, quiet = "FIRST_QUARTILE", "NONE"
        for weeks, streak in (
            ([[quiet, busy], [busy, busy]], (3, 0)),
            ([[busy, busy], [busy, quiet]], (3, 0)),  # Today is not over yet.
            ([[busy, busy, quiet, quiet, quiet]], (2, 2)),
            ([[busy, quiet, busy]], (1, 0)),
            ([[quiet, quiet]], (0, 2)),
        ):
            with self.subTest(weeks=weeks), web(activity=year(*weeks)):
                self.assertEqual(load().streak, streak)
        self.assertEqual(Live().streak, (0, 0))

    def test_no_activity_without_a_calendar(self) -> None:
        # GitHub answers a refused query with status 200 and a list of errors.
        for reply in ({"errors": [{"message": "no"}]}, {"data": {"user": None}}, year(["NEW"])):
            with self.subTest(reply=reply), web(activity=reply):
                self.assertEqual(load().weeks, ())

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
            Weather.CLOUDY: (3,),
            Weather.FOG: (45, 48),
            Weather.RAIN: (51, 65, 67, 80, 82),
            Weather.STORM: (95, 96, 99),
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
                self.assertIs(load().playing is not None, on)

    def test_match_that_moved_to_the_results(self) -> None:
        with web(next_match={"events": None}, last_match=match("results", timedelta(minutes=30))):
            self.assertIsNotNone(load().playing)

    def test_no_match_planned(self) -> None:
        with web(next_match={"events": None}, last_match={"results": None}):
            self.assertIsNone(load().playing)

    def test_live_score(self) -> None:
        shown = {("2H", "74"): "74'", ("HT", "45"): "HT", ("1H", None): "1H"}
        for (status, minute), clock in shown.items():
            with self.subTest(status=status), web(scores=score(status, minute)):
                self.assertEqual(load().playing, Score("Espanyol", "Barcelona", (1, 2), clock))

    def test_score_of_another_team(self) -> None:
        with web(scores=score("2H", "74", away="1")):
            self.assertIsNone(load().playing)

    def test_live_status_beats_the_calendar(self) -> None:
        # Kick-off was 100 minutes ago, so the calendar alone says that they still play.
        started = match("events", timedelta(minutes=100))
        for status, on in (("FT", False), ("PST", False), ("NS", True), ("2H", True)):
            with self.subTest(status=status), web(next_match=started, scores=score(status)):
                self.assertIs(load().playing is not None, on)

    def test_match_without_live_scores_has_no_goals(self) -> None:
        with web(next_match=match("events", timedelta(minutes=30))):
            self.assertEqual(load().playing, Score("Espanyol", "Barcelona"))

    def test_next_match_is_in_the_future(self) -> None:
        for days, ahead in ((-3, True), (3, False)):
            with self.subTest(days=days), web(next_match=match("events", timedelta(days=days))):
                self.assertIs(load().fixture is not None, ahead)

    def test_postponed_match_is_not_next(self) -> None:
        moved = match("events", timedelta(days=-3))
        moved["events"][0]["strPostponed"] = "yes"
        with web(next_match=moved):
            self.assertIsNone(load().fixture)
