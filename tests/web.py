"""A stand-in for the web services that the room reads."""

import io
import json
from collections.abc import Generator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import patch
from urllib.error import URLError
from urllib.request import Request

type Reply = dict[str, Any]

NOW = datetime.now(UTC)
# A part of the address of each source that has to be right for the answer to be about me.
SOURCES = {
    "github": "api.github.com/search/commits?q=author:aightmunam+is:public&",
    "activity": "api.github.com/graphql",
    "weather": "api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.40&",
    "next_match": "/eventsnext.php?id=133739",
    "last_match": "/eventslast.php?id=133739",
    "scores": "/livescore.php?s=Soccer",
}


def commit(
    repo: str,
    message: str,
    *,
    owner: str = "aightmunam",
    private: bool = False,
    when: datetime = NOW - timedelta(days=1),
) -> Reply:
    """One hit of GitHub's commit search."""
    return {
        "repository": {"name": repo, "private": private, "owner": {"login": owner}},
        "commit": {"message": message, "author": {"date": when.isoformat()}},
    }


def match(key: str, ago: timedelta) -> Reply:
    """A football reply with one match that started this long ago."""
    event = {
        "strHomeTeam": "Espanyol",
        "strAwayTeam": "Barcelona",
        "strTimestamp": f"{NOW - ago:%Y-%m-%dT%H:%M:%S}",
        "strPostponed": "no",
    }
    return {key: [event]}


def score(status: str, minute: str | None = None, *, away: str = "133739") -> Reply:
    """The live scores with one match that stands at 1-2."""
    event = {
        "idHomeTeam": "133734",
        "idAwayTeam": away,
        "strHomeTeam": "Espanyol",
        "strAwayTeam": "Barcelona",
        "intHomeScore": "1",
        "intAwayScore": "2",
        "strStatus": status,
        "strProgress": minute,
    }
    return {"livescore": [event]}


def sky(code: int) -> Reply:
    """Open-Meteo's reply for one WMO weather code."""
    return {"current": {"weather_code": code}}


def year(*weeks: list[str], today: int = 0) -> Reply:
    """GitHub's activity calendar with the level of each day, and what I did on the last one."""
    days = [
        {"contributionDays": [{"contributionLevel": day, "contributionCount": 0} for day in week]}
        for week in weeks
    ]
    days[-1]["contributionDays"][-1]["contributionCount"] = today
    calendar = {"contributionCalendar": {"weeks": days}}
    return {"data": {"user": {"contributionsCollection": calendar}}}


@contextmanager
def web(**replies: Reply) -> Generator[None]:
    """Answer each named service with its reply. Every other service is down."""

    def answer(request: Request, timeout: float) -> io.BytesIO:
        del timeout
        for name, reply in replies.items():
            if SOURCES[name] in request.full_url:
                return io.BytesIO(json.dumps(reply).encode())
        raise URLError("down")

    with patch("room.live.urlopen", answer):
        yield
