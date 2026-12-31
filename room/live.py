"""Public live data for the room. Each source falls back to a default when it is down."""

import json
import logging
import os
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from http.client import HTTPException
from typing import Any, NamedTuple
from urllib.request import Request, urlopen

log = logging.getLogger(__name__)

USER = "aightmunam"
BARCELONA = 133739  # The team's id at TheSportsDB.
SHOWN = 5  # Commits on the PC screen.

COMMITS_URL = (
    f"https://api.github.com/search/commits?q=author:{USER}+is:public"
    "&sort=author-date&order=desc&per_page=20"
)
WEATHER_URL = (
    "https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.40&current=weather_code"
)
MATCH_URL = "https://www.thesportsdb.com/api/v1/json/123/{feed}.php?id={team}"


class Weather(StrEnum):
    """The weather that the window can show."""

    CLEAR = "clear"
    CLOUDY = "cloudy"
    RAIN = "rain"
    SNOW = "snow"


class Commit(NamedTuple):
    """One line in the commit log."""

    repo: str
    message: str
    when: datetime


@dataclass(frozen=True)
class Live:
    """What the outside world says right now."""

    commits: tuple[Commit, ...] = ()
    weather: Weather = Weather.CLEAR
    match_on: bool = False


def get(url: str, token: str | None = None) -> dict[str, Any]:
    """Fetch one JSON object."""
    headers = {"User-Agent": "pixel-room"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=15) as reply:
        found: dict[str, Any] = json.load(reply)
    return found


def commits() -> tuple[Commit, ...]:
    """My newest commits in my own public repos.

    Anyone can write my name or a future date into a commit, so the search result is not enough.
    """
    now = datetime.now(UTC)
    found = [
        Commit(
            item["repository"]["name"],
            item["commit"]["message"].partition("\n")[0],
            datetime.fromisoformat(item["commit"]["author"]["date"]),
        )
        for item in get(COMMITS_URL, os.environ.get("GITHUB_TOKEN"))["items"]
        if item["repository"]["owner"]["login"] == USER and not item["repository"]["private"]
    ]
    return tuple([commit for commit in found if commit.when <= now][:SHOWN])


def weather() -> Weather:
    """The weather in Berlin."""
    return weather_from(get(WEATHER_URL)["current"]["weather_code"])


def weather_from(code: int) -> Weather:
    """What the window shows for a WMO weather code."""
    if code in {71, 73, 75, 77, 85, 86}:
        return Weather.SNOW
    if code >= 51:
        return Weather.RAIN
    return Weather.CLOUDY if code >= 3 else Weather.CLEAR


def match_on() -> bool:
    """Tell if Barcelona play now."""
    now = datetime.now(UTC)
    return any(
        is_playing(datetime.fromisoformat(event["strTimestamp"]).replace(tzinfo=UTC), now)
        for feed, key in (("eventsnext", "events"), ("eventslast", "results"))
        for event in get(MATCH_URL.format(feed=feed, team=BARCELONA)).get(key) or []
        if event.get("strTimestamp")
    )


def is_playing(start: datetime, now: datetime) -> bool:
    """Tell if a match is on: from kick-off to two hours after it."""
    return start <= now <= start + timedelta(hours=2)


def attempt[T](source: Callable[[], T], fallback: T) -> T:
    """Ask one source. A dead source or a strange reply must not stop the drawing."""
    try:
        return source()
    except (OSError, HTTPException, LookupError, TypeError, ValueError, AttributeError) as error:
        log.warning("%s: %r", source.__name__, error)
        return fallback


def load() -> Live:
    """Ask every source."""
    default = Live()
    return Live(
        attempt(commits, default.commits),
        attempt(weather, default.weather),
        attempt(match_on, default.match_on),
    )
