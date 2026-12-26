"""When the plug of the boiler is on. Plain decisions, without Home Assistant.

The boiler has its own thermostat, so a plug that is on too long costs little, and one that stays
off leaves a home without hot water. So every day has a turn, also when there is no forecast. A turn
is as long as someone asked for, counted in time that the plug was really on. Who uses the plug
by hand is always right: then Wattide keeps off until the next day.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from .boiler import length_of
from .core.measurements import midnight

# A look every minute. After a longer silence nobody knows whether the plug was on.
SURE = 300
# Used by hand just before midnight, it stays as it is for at least this long.
BY_HAND = 3 * 3600


@dataclass(frozen=True)
class Hours:
    """The last moments of a day."""

    latest: int  # to start and still have the whole turn
    closes: int


def hours_of(window: Sequence[time | None], on_for: int, day: date, tz: ZoneInfo) -> Hours:
    until = window[1] if length_of(window) >= on_for else None
    if until is None or until == time(0):
        closes = midnight(day + timedelta(days=1), tz)
    else:
        closes = int(datetime.combine(day, until, tz).timestamp())
    return Hours(closes - on_for, closes)


@dataclass
class Turn:
    """What is remembered about the plug."""

    day: str | None = None  # of the last turn: the day on which it ends
    start: int = 0
    end: int = 0
    closes: int = 0
    on_s: int = 0  # how long the plug was on in this turn
    over: bool = True
    looked: int = 0
    by_hand_until: int = 0

    def active(self, now: int) -> bool:
        return not self.over and now >= self.by_hand_until

    def had(self, day: date) -> bool:
        return self.day == day.isoformat()

    def use_by_hand(self, now: int, tz: ZoneInfo) -> None:
        tomorrow = datetime.fromtimestamp(now, tz).date() + timedelta(days=1)
        self.by_hand_until = max(midnight(tomorrow, tz), now + BY_HAND)
        self.over = True

    def take_over(self, on_for: int) -> None:
        """Wattide may use the plug again. A turn that was cut short is done over."""
        self.by_hand_until = 0
        if self.on_s < on_for:
            self.day = None

    def look(
        self,
        now: int,
        tz: ZoneInfo,
        planned: int | None,
        hours: Hours,
        on_for: int,
        is_on: bool,
        heating: bool,
    ) -> bool | None:
        """Whether the plug should be on, or None when someone uses it by hand.

        `planned` is the start that the forecast of today found, `heating` what the meter shows."""
        passed, self.looked = now - self.looked, now
        if now < self.by_hand_until:
            return None
        if not self.over:
            if is_on:
                self.on_s += min(max(passed, 0), SURE)
            # Water that isn't hot yet gets more time, as long as the chosen hours allow it.
            busy = self.on_s < on_for or (heating and now < self.closes)
            if now < self.end or busy:
                return True
            self.over = True
        today = datetime.fromtimestamp(now, tz).date()
        if self.had(today) or not (now >= hours.latest or planned is not None and planned <= now):
            return False
        self.start, self.end, self.on_s, self.over = now, now + on_for, 0, False
        self.day = datetime.fromtimestamp(self.end - 1, tz).date().isoformat()
        self.closes = max(self.end, hours.closes)
        return True
