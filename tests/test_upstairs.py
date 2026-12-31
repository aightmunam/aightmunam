"""What the commit log on the PC says."""

import unittest
from datetime import UTC, datetime, timedelta

from room.live import Commit
from room.upstairs import entry, on_screen

NOW = datetime(2026, 6, 8, 12, tzinfo=UTC)


def commit(message: str, age: timedelta = timedelta()) -> Commit:
    """A commit of this age."""
    return Commit("repo", message, NOW - age)


class LogTest(unittest.TestCase):
    """The lines of the log, and its loop."""

    def test_age(self) -> None:
        for age, shown in (
            (timedelta(minutes=59), "0H"),
            (timedelta(hours=23), "23H"),
            (timedelta(days=3, hours=5), "3D"),
        ):
            with self.subTest(age=age):
                _, first = next(entry(commit("x", age), NOW))
                self.assertEqual(first.split(), ["REPO", shown])

    def test_long_message_fits(self) -> None:
        lines = [line for _, line in entry(commit("word " * 30), NOW)]
        self.assertEqual(len(lines), 3)
        self.assertLessEqual(max(map(len, lines)), 20)
        self.assertTrue(lines[-1].endswith(".."))

    def test_loop_ends_as_it_starts(self) -> None:
        # Parts of three commits fit on the screen at once.
        for count in (1, 2, 5):
            with self.subTest(count=count):
                shown = on_screen(tuple(commit(str(n)) for n in range(count)))
                self.assertEqual(shown[count : count + 3], shown[:3])
                self.assertEqual(len(shown), count + 3)
