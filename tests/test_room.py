"""The file that `python3 -m room` writes."""

import io
import re
import tempfile
import unittest
from contextlib import redirect_stderr
from datetime import timedelta
from pathlib import Path
from xml.etree import ElementTree as ET

from room.__main__ import main

from .web import Reply, commit, match, score, sky, web, year

SVG = "{http://www.w3.org/2000/svg}"
NIGHT = "2026-06-08T23:30"
CEILING, HEIGHT = 32, 864  # Rows of the drawing, in SVG units. The glass starts at the ceiling.


def rows(group: ET.Element) -> set[tuple[int, int]]:
    """The left edge and each row of every box in a group, in SVG units."""
    paths = "".join(path.get("d", "") for path in group.iter(f"{SVG}path"))
    boxes = re.findall(r"M(-?\d+) (-?\d+)h\d+v(\d+)", paths)
    return {(int(x), row) for x, y, h in boxes for row in range(int(y), int(y) + int(h), 4)}


def motions(svg: str) -> set[str | None]:
    """The animations in a drawing."""
    return {part.get("class") for part in ET.fromstring(svg).iter(f"{SVG}g")}


class CommandTest(unittest.TestCase):
    """What the command refuses."""

    def test_preview_flags_need_a_time(self) -> None:
        for flags in (["--weather", "rain"], ["--match"]):
            with (
                self.subTest(flags=flags),
                redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit),
            ):
                main(["never-written.svg", *flags])


class RoomTest(unittest.TestCase):
    """A drawing is safe to show as an image, and shows the moment."""

    def setUp(self) -> None:
        """Make a folder for the drawings, and hide the warnings of dead sources."""
        self.enterContext(self.assertLogs(level="WARNING"))
        self.target = Path(self.enterContext(tempfile.TemporaryDirectory())) / "room.svg"

    def draw(self, *args: str, commits: tuple[str, ...] = (), **replies: Reply) -> str:
        """Run the command, and read what it wrote."""
        with web(github={"items": [commit("repo", message) for message in commits]}, **replies):
            main([str(self.target), *args])
        return self.target.read_text(encoding="utf-8")

    def test_draws_now(self) -> None:
        self.assertEqual(ET.fromstring(self.draw()).tag, f"{SVG}svg")

    def test_github_can_show_every_activity(self) -> None:
        # GitHub shows an SVG as an image, which cannot run scripts or load other files.
        hours = (3, 7, 8, 9, 12, 18, 19, 20, 21)
        for args in [[f"2026-06-08T{hour:02}:30"] for hour in hours] + [
            ["2026-06-08T08:00"],  # Push-ups. The dumbbells come at half past.
            ["2026-06-06T10:30"],  # Yoga, on a Saturday.
            ["2026-06-08T21:00", "--match"],
        ]:
            with self.subTest(args=args):
                svg = self.draw(*args, commits=("<b> & 'quotes' \u00fc \U0001f389",))
                tags = {part.tag for part in ET.fromstring(svg).iter()}
                self.assertFalse(tags & {f"{SVG}script", f"{SVG}image", f"{SVG}foreignObject"})
                self.assertNotIn("href", svg)
                self.assertNotIn("@import", svg)

    def test_weather_falls_outside(self) -> None:
        falling = {"rain", "snow"}
        for weather, shown in (
            ("clear", set()),
            ("fog", set()),
            ("rain", {"rain"}),
            ("storm", {"rain"}),
            ("snow", {"snow"}),
        ):
            with self.subTest(weather=weather):
                found = motions(self.draw("2026-06-08T10:00", "--weather", weather))
                self.assertEqual(found & falling, shown)

    def test_lightning_only_in_a_storm(self) -> None:
        for weather, flashes in (("storm", True), ("rain", False)):
            with self.subTest(weather=weather):
                drawing = self.draw("2026-06-08T10:00", "--weather", weather)
                self.assertIs("flash" in motions(drawing), flashes)

    def test_fog_hides_the_view(self) -> None:
        time = "2026-06-08T10:00"
        views = {self.draw(time, "--weather", weather) for weather in ("clear", "cloudy", "fog")}
        self.assertEqual(len(views), 3)

    def test_coffee_cups_count_the_work_of_today(self) -> None:
        time = "2026-06-08T10:00"
        desks = [
            self.draw(time, activity=year(["NONE"], today=done)) for done in (0, 1, 6, 7, 30, 99)
        ]
        none, one, still_one, two, five, most = desks
        self.assertEqual(len({none, one, two, five}), 4)
        self.assertEqual((one, five), (still_one, most))

    def test_details_plant_follows_my_streak(self) -> None:
        busy, quiet = ["FIRST_QUARTILE"], ["NONE"]
        calendars = (
            [quiet],
            [busy * 4],
            [busy * 12],
            [busy * 40],
            [busy * 12 + quiet * 3],
            [busy * 12 + quiet * 9],
        )
        time = "2026-06-08T12:00"
        drawings = {self.draw(time, activity=year(*weeks)) for weeks in calendars}
        self.assertEqual(len(drawings), len(calendars))

    def test_details_chai_steams_at_tea_time(self) -> None:
        self.assertIn("zzz", motions(self.draw("2026-06-08T16:30")))
        self.assertNotIn("zzz", motions(self.draw("2026-06-08T15:30")))

    def test_moon_changes_with_the_day(self) -> None:
        # Two clear nights at the same hour, half a month apart.
        self.assertNotEqual(self.draw("2026-01-03T23:30"), self.draw("2026-01-18T23:30"))

    def test_falling_weather_loops_without_a_jump(self) -> None:
        # The loop moves the drops down by one height, so the first and last frame must match.
        for weather in ("rain", "snow"):
            with self.subTest(weather=weather):
                drawing = ET.fromstring(self.draw("2026-06-08T10:00", "--weather", weather))
                drops = rows(next(g for g in drawing.iter(f"{SVG}g") if g.get("class") == weather))
                first = {(x, y) for x, y in drops if CEILING <= y < HEIGHT}
                last = {(x, y + HEIGHT) for x, y in drops if CEILING <= y + HEIGHT < HEIGHT}
                self.assertEqual(first, last)

    def test_live_weather_and_match_reach_the_drawing(self) -> None:
        # This is the command that the schedule runs.
        self.assertIn("rain", motions(self.draw(weather=sky(61))))
        playing = match("events", timedelta(minutes=30))
        self.assertNotEqual(self.draw(next_match=playing), self.draw())

    def test_tv_shows_the_score_and_the_next_match(self) -> None:
        playing = match("events", timedelta(minutes=30))
        no_goals = self.draw(next_match=playing)
        self.assertNotEqual(self.draw(next_match=playing, scores=score("1H", "30")), no_goals)
        evening = "2026-06-08T18:30"
        soon = match("events", timedelta(days=-3))
        self.assertNotEqual(self.draw(evening, next_match=soon), self.draw(evening))

    def test_a_busy_day_lights_its_own_window(self) -> None:
        drawings = {
            self.draw(NIGHT, activity=year(*weeks))
            for weeks in (
                [["NONE"] * 7] * 53,
                [["NONE"] * 7] * 52 + [["FIRST_QUARTILE"]],
                [["NONE"] * 7] * 52 + [["FOURTH_QUARTILE"]],
                [["NONE"] * 7] * 52 + [["NONE", "FOURTH_QUARTILE"]],
            )
        }
        self.assertEqual(len(drawings), 4)

    def test_fireworks_only_on_a_party_night(self) -> None:
        nights = {"2026-12-31": True, "2026-08-14": True, "2026-10-03": True, "2026-12-30": False}
        for day, party in nights.items():
            with self.subTest(day=day):
                self.assertIs("boom" in motions(self.draw(f"{day}T22:30")), party)

    def test_i_can_be_seen_doing_things(self) -> None:
        self.assertIn("zzz", motions(self.draw("2026-06-08T03:00")))
        self.assertIn("keepup", motions(self.draw("2026-06-08T18:30")))

    def test_title_tells_the_minute(self) -> None:
        self.assertIn("<title>My room at 21:37 in Berlin</title>", self.draw("2026-06-08T21:37"))

    def test_new_commits_change_the_screen(self) -> None:
        for hour in (3, 10, 21):  # Asleep, at work, and at the PC in the evening.
            time = f"2026-06-08T{hour:02}:00"
            with self.subTest(time=time):
                one, two = (self.draw(time, commits=(text,)) for text in ("one", "two"))
                self.assertNotEqual(one, two)

    def test_motion_stops_on_request(self) -> None:
        self.assertIn(
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}", self.draw()
        )

    def test_same_moment_same_drawing(self) -> None:
        time = "2026-12-07T19:00"
        self.assertEqual(self.draw(time), self.draw(time))
