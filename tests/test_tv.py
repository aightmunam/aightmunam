"""The words on the TV."""

import unittest
from datetime import datetime

from room.scene import BERLIN
from room.tv import code, kick_off


def berlin(text: str) -> datetime:
    """A Berlin time."""
    return datetime.fromisoformat(text).replace(tzinfo=BERLIN)


class TvTest(unittest.TestCase):
    """The names and times of matches fit on a small screen."""

    def test_kick_off(self) -> None:
        now = berlin("2026-12-31T18:00")
        starts = {
            "2026-12-31T21:00": "TODAY 21:00",
            "2027-01-02T20:00+00:00": "SAT 21:00",
            "2027-01-06T21:00": "WED 21:00",
            "2027-01-07T21:00": "7 JAN",
        }
        for start, shown in starts.items():
            with self.subTest(start=start):
                when = datetime.fromisoformat(start)
                self.assertEqual(kick_off(when if when.tzinfo else berlin(start), now), shown)

    def test_team_codes(self) -> None:
        teams = {
            "Barcelona": "BAR",
            "Real Madrid": "RMA",
            "Atl\u00e9tico Madrid": "ATM",
            "Athletic Bilbao": "ATH",
            "\u00c9ibar": "EIB",
        }
        for team, shown in teams.items():
            with self.subTest(team=team):
                self.assertEqual(code(team), shown)
