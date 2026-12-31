"""The moment that the picture shows: the hour, the light outside, and what I do."""

import math
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import IntEnum, StrEnum, auto
from functools import cached_property
from zoneinfo import ZoneInfo

from .live import Live, Weather

BERLIN, LAT, LON = ZoneInfo("Europe/Berlin"), 52.52, 13.40
STILL_UP = timedelta(minutes=90)  # A commit keeps me out of bed for this long.
TEA_TIME = range(16, 18)
NEW_MOON, LUNATION = datetime(2000, 1, 6, 18, 14, tzinfo=UTC), 29.530588853  # Days.


class Activity(StrEnum):
    """What I can be doing."""

    SLEEP = auto()
    COFFEE = auto()
    CODE = auto()
    READ = auto()
    WORKOUT = auto()
    YOGA = auto()
    FOOTBALL = auto()
    MUSIC = auto()
    CONSOLE = auto()
    PC = auto()
    MATCH = auto()  # Never planned. A live Barcelona match replaces the plan.


# What I do from each hour on. Edit these to change my day.
WEEKDAY = {
    0: Activity.SLEEP,
    7: Activity.COFFEE,
    8: Activity.WORKOUT,
    9: Activity.CODE,
    12: Activity.READ,
    13: Activity.CODE,
    18: Activity.FOOTBALL,
    19: Activity.MUSIC,
    20: Activity.CONSOLE,
    21: Activity.PC,
    22: Activity.READ,
    23: Activity.SLEEP,
}
WEEKEND = {
    0: Activity.SLEEP,
    9: Activity.COFFEE,
    10: Activity.YOGA,
    11: Activity.READ,
    13: Activity.MUSIC,
    15: Activity.FOOTBALL,
    17: Activity.PC,
    19: Activity.CONSOLE,
    21: Activity.MUSIC,
    23: Activity.READ,
}


class Party(StrEnum):
    """A day with fireworks."""

    NEW_YEAR = auto()
    PAKISTAN = auto()  # Independence day.
    GERMANY = auto()  # Unity day.


PARTIES = {  # Month and day.
    (1, 1): Party.NEW_YEAR,
    (8, 14): Party.PAKISTAN,
    (10, 3): Party.GERMANY,
    (12, 31): Party.NEW_YEAR,
}


class Season(IntEnum):
    """A quarter of the year. Each starts with a month: December, March, June, September."""

    WINTER = 0
    SPRING = 1
    SUMMER = 2
    AUTUMN = 3


class Phase(IntEnum):
    """How light it is outside, darkest first."""

    NIGHT = auto()
    DUSK = auto()
    SUNSET = auto()  # The lamps go on from here down.
    LOW_SUN = auto()
    DAY = auto()


def sun_height(now: datetime) -> float:
    """Height of the sun over Berlin in degrees, good to about one degree."""
    utc = now.astimezone(UTC)
    day = utc.timetuple().tm_yday
    declination = math.radians(-23.44 * math.cos(math.radians(360 / 365 * (day + 10))))
    hour_angle = math.radians(15 * (utc.hour + utc.minute / 60 - 12) + LON)
    lat = math.radians(LAT)
    return math.degrees(
        math.asin(
            math.sin(lat) * math.sin(declination)
            + math.cos(lat) * math.cos(declination) * math.cos(hour_angle)
        )
    )


def moon_age(now: datetime) -> float:
    """How far the moon is through its month: 0 is new, 0.5 is full. Good to about half a day."""
    return (now - NEW_MOON).total_seconds() / 86400 / LUNATION % 1


@dataclass(frozen=True)
class Scene:
    """One moment in the loft. `now` is Berlin time."""

    now: datetime
    live: Live

    @cached_property
    def sun(self) -> float:
        """Height of the sun in degrees."""
        return sun_height(self.now)

    @cached_property
    def phase(self) -> Phase:
        """How light it is outside."""
        if self.sun > 8:
            return Phase.DAY
        if self.sun >= 3:
            return Phase.LOW_SUN
        if self.sun > -1:
            return Phase.SUNSET
        return Phase.DUSK if self.sun > -8 else Phase.NIGHT

    @cached_property
    def season(self) -> Season:
        """The season in Berlin."""
        return Season(self.now.month % 12 // 3)

    @cached_property
    def party(self) -> Party | None:
        """What the city celebrates. New Year lasts from 18:00 until three in the morning."""
        date = self.now.month, self.now.day
        if (date == (12, 31) and self.now.hour < 18) or (date == (1, 1) and self.now.hour >= 3):
            return None
        return PARTIES.get(date)

    @cached_property
    def doing(self) -> Activity:
        """What I do now."""
        if self.live.playing:
            return Activity.MATCH
        if self.planned is Activity.SLEEP and self.party is Party.NEW_YEAR:
            return Activity.MUSIC
        return Activity.CODE if self.up_late else self.planned

    @cached_property
    def planned(self) -> Activity:
        """What my plan says for this hour."""
        plan = WEEKEND if self.now.weekday() >= 5 else WEEKDAY
        return plan[max(hour for hour in plan if hour <= self.now.hour)]

    @cached_property
    def up_late(self) -> bool:
        """Tell if I should sleep, but a new commit says that I still write code."""
        return self.planned is Activity.SLEEP and any(
            timedelta(0) <= self.now - commit.when < STILL_UP for commit in self.live.commits
        )

    @cached_property
    def tea_time(self) -> bool:
        """Tell if chai is on the stove."""
        return self.now.hour in TEA_TIME

    @cached_property
    def dark(self) -> bool:
        """Tell if the room needs its lamps."""
        return self.phase <= Phase.SUNSET

    @cached_property
    def awake(self) -> bool:
        """Tell if I am up."""
        return self.doing is not Activity.SLEEP

    @cached_property
    def lamps_on(self) -> bool:
        """Tell if the lamps are lit."""
        return self.dark and self.awake

    @cached_property
    def at_desk(self) -> bool:
        """Tell if I use the PC."""
        return self.doing in {Activity.CODE, Activity.PC}

    @cached_property
    def exercising(self) -> bool:
        """Tell if I need the floor in front of the kitchen island."""
        return self.doing in {Activity.WORKOUT, Activity.YOGA}

    @cached_property
    def at_tv(self) -> bool:
        """Tell if I use the TV."""
        return self.doing in {Activity.CONSOLE, Activity.MATCH}

    @cached_property
    def clear(self) -> bool:
        """Tell if the sky is clear."""
        return self.live.weather is Weather.CLEAR

    @cached_property
    def raining(self) -> bool:
        """Tell if I came home with a wet umbrella."""
        return self.live.weather in {Weather.RAIN, Weather.STORM}

    @cached_property
    def wet(self) -> bool:
        """Tell if it rains or snows."""
        return self.raining or self.live.weather is Weather.SNOW
