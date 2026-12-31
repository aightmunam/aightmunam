"""Public live data for the room. Each source falls back to a default when it is down."""

import json
import logging
import os
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from http.client import HTTPException
from itertools import takewhile
from typing import Any, NamedTuple
from urllib.request import Request, urlopen

log = logging.getLogger(__name__)

USER = "aightmunam"
BARCELONA, BARCELONA_NAME = 133739, "Barcelona"  # The team at TheSportsDB.
SHOWN = 5  # Commits on the PC screen.

COMMITS_URL = (
    f"https://api.github.com/search/commits?q=author:{USER}+is:public"
    "&sort=author-date&order=desc&per_page=20"
)
ACTIVITY_URL = "https://api.github.com/graphql"
ACTIVITY = f"""{{ user(login: "{USER}") {{ contributionsCollection {{ contributionCalendar {{
  weeks {{ contributionDays {{ contributionLevel contributionCount }} }}
}} }} }} }}"""
LEVELS = ("NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE")
WEATHER_URL = (
    "https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.40&current=weather_code"
)
MATCH_URL = "https://www.thesportsdb.com/api/v1/json/123/{feed}.php?id={team}"
SCORES_URL = "https://www.thesportsdb.com/api/v1/json/123/livescore.php?s=Soccer"
NOT_STARTED = "NS"
IN_PLAY = {"1H", "HT", "2H", "ET", "BT", "P"}  # Halves, breaks, extra time and penalties.


class Weather(StrEnum):
    """The weather that the window can show."""

    CLEAR = "clear"
    CLOUDY = "cloudy"
    FOG = "fog"
    RAIN = "rain"
    STORM = "storm"
    SNOW = "snow"


class Day(NamedTuple):
    """One day on GitHub."""

    level: int  # How busy it was, from 0 to 4.
    done: int  # Commits, pull requests, reviews and issues.


type Week = tuple[Day, ...]  # Sunday first.


class Commit(NamedTuple):
    """One line in the commit log."""

    repo: str
    message: str
    when: datetime


class Fixture(NamedTuple):
    """A Barcelona match in the calendar."""

    home: str
    away: str
    start: datetime


class Score(NamedTuple):
    """A Barcelona match on the pitch. Without a live score, `goals` is None."""

    home: str
    away: str
    goals: tuple[int, int] | None = None
    clock: str = ""


class Streak(NamedTuple):
    """My last run of busy days on GitHub."""

    days: int
    idle: int  # Whole days since it ended. Today does not count, because it is not over.


@dataclass(frozen=True)
class Live:
    """What the outside world says right now."""

    commits: tuple[Commit, ...] = ()
    weather: Weather = Weather.CLEAR
    playing: Score | None = None
    fixture: Fixture | None = None
    weeks: tuple[Week, ...] = ()  # The last year on GitHub, oldest first.

    @property
    def streak(self) -> Streak:
        """How many days in a row I did something, and for how long I have done nothing."""
        busy = [day.level > 0 for week in reversed(self.weeks) for day in reversed(week)]
        if True not in busy:
            return Streak(0, len(busy))
        quiet = busy.index(True)
        days = sum(1 for _ in takewhile(bool, busy[quiet:]))
        return Streak(days, max(0, quiet - 1))


def get(url: str, token: str | None = None, query: str | None = None) -> dict[str, Any]:
    """Fetch one JSON object. A GraphQL query goes in the body."""
    headers = {"User-Agent": "pixel-room"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps({"query": query}).encode() if query else None
    with urlopen(Request(url, body, headers), timeout=15) as reply:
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


def activity() -> tuple[Week, ...]:
    """How busy I was on each day of the last year: the graph on my GitHub profile."""
    user = get(ACTIVITY_URL, os.environ.get("GITHUB_TOKEN"), ACTIVITY)["data"]["user"]
    return tuple(
        tuple(
            Day(LEVELS.index(day["contributionLevel"]), day["contributionCount"])
            for day in week["contributionDays"]
        )
        for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]
    )


def weather() -> Weather:
    """The weather in Berlin."""
    return weather_from(get(WEATHER_URL)["current"]["weather_code"])


def weather_from(code: int) -> Weather:
    """What the window shows for a WMO weather code."""
    if code in {71, 73, 75, 77, 85, 86}:
        return Weather.SNOW
    if code >= 95:
        return Weather.STORM
    if code >= 51:
        return Weather.RAIN
    if code in {45, 48}:
        return Weather.FOG
    return Weather.CLOUDY if code >= 3 else Weather.CLEAR


def upcoming() -> tuple[Fixture, ...]:
    """The next Barcelona matches."""
    return calendar("eventsnext", "events")


def started() -> tuple[Fixture, ...]:
    """The last Barcelona matches. One that is on can be here already."""
    return calendar("eventslast", "results")


def calendar(feed: str, key: str) -> tuple[Fixture, ...]:
    """The Barcelona matches in one feed."""
    return tuple(
        Fixture(
            event["strHomeTeam"],
            event["strAwayTeam"],
            datetime.fromisoformat(event["strTimestamp"]).replace(tzinfo=UTC),
        )
        for event in get(MATCH_URL.format(feed=feed, team=BARCELONA)).get(key) or []
        if event.get("strTimestamp") and event.get("strPostponed") != "yes"
    )


def scoreboard() -> tuple[str, Score] | None:
    """The status and the score of today's Barcelona match, if the live scores have one."""
    for event in get(SCORES_URL).get("livescore") or []:
        if str(BARCELONA) in {event["idHomeTeam"], event["idAwayTeam"]}:
            status, minute = event["strStatus"], event.get("strProgress")
            goals = event.get("intHomeScore"), event.get("intAwayScore")
            return status, Score(
                event["strHomeTeam"],
                event["strAwayTeam"],
                None if None in goals else (int(goals[0]), int(goals[1])),
                f"{minute}'" if minute and status != "HT" else status,
            )
    return None


def match_now(
    planned: tuple[Fixture, ...], board: tuple[str, Score] | None, now: datetime
) -> Score | None:
    """The match that is on. The calendar decides until the live scores know more."""
    if board and board[0] != NOT_STARTED:
        status, score = board
        return score if status in IN_PLAY else None
    on = (Score(match.home, match.away) for match in planned if is_playing(match.start, now))
    return next(on, None)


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
    now = datetime.now(UTC)
    none: tuple[Fixture, ...] = ()
    planned = attempt(upcoming, none) + attempt(started, none)
    ahead = [match for match in planned if match.start > now]
    return Live(
        attempt(commits, default.commits),
        attempt(weather, default.weather),
        match_now(planned, attempt(scoreboard, None), now),
        min(ahead, key=lambda match: match.start, default=None),
        attempt(activity, default.weeks),
    )
