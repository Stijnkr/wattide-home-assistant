"""Turns readings into what a household wants to know about a day, week or month.

Plain calculations without a database, network or clock. Everything follows from the energy
balance of a home without a battery:

    use = import - export + solar        used directly = solar - export
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Literal
from zoneinfo import ZoneInfo

from .forecast import SLOT_HOURS, Measured
from .schemas import SLOT

Period = Literal["day", "week", "month"]
# A device measured in fewer of the quarters of the house than this has a total that is too low.
NEARLY_ALL = 0.9


@dataclass(frozen=True)
class Totals:
    """Energy in Wh. None when there is no reading that tells."""

    import_wh: float | None
    export_wh: float | None
    solar_wh: float | None
    use_wh: float | None
    direct_wh: float | None  # solar power that was used in the home right away
    without_solar: int  # quarters that are missing from the last three


def period_of(day: date, period: Period) -> tuple[date, date]:
    """The first day of the period around `day`, and the first day after it."""
    if period == "day":
        return day, day + timedelta(days=1)
    if period == "week":
        monday = day - timedelta(days=day.weekday())
        return monday, monday + timedelta(days=7)
    first = day.replace(day=1)
    return first, (first + timedelta(days=31)).replace(day=1)


def days_between(first: date, end: date) -> Iterator[date]:
    for i in range((end - first).days):
        yield first + timedelta(days=i)


def midnight(day: date, tz: ZoneInfo) -> int:
    """The start of a local day. Days are 23 or 25 hours long when the clock changes."""
    return int(datetime(day.year, day.month, day.day, tzinfo=tz).timestamp())


def add_up(readings: Iterable[Measured]) -> Totals:
    every = list(readings)
    if not every:
        return Totals(None, None, None, None, None, 0)
    imported = sum(m.import_wh for m in every)
    exported = sum(m.export_wh for m in every)
    known = [m for m in every if m.solar_wh is not None]
    if not known:
        return Totals(imported, exported, None, None, None, len(every))
    # Without solar the use of a quarter is unknown, so its import and export stay out too.
    solar = sum(m.solar_wh or 0.0 for m in known)
    direct = min(max(solar - sum(m.export_wh for m in known), 0.0), solar)
    use = direct + sum(m.import_wh for m in known)
    return Totals(imported, exported, solar, use, direct, len(every) - len(known))


def use_w(m: Measured) -> float | None:
    """Average power the home used in a quarter, or None when that can't be known."""
    if m.solar_wh is None:
        return None
    # Two meters never agree to the second, which can make this a little less than nothing.
    return max(m.import_wh - m.export_wh + m.solar_wh, 0.0) / SLOT_HOURS


def missing(readings: Mapping[int, Measured], start: int, end: int, first: int, last: int) -> int:
    """Quarters without a reading, not counting those before the first or after the last ever."""
    start, end = max(start, first), min(end, last + SLOT)
    return sum(ts not in readings for ts in range(start, end, SLOT))


def last_word(runs: Iterable[tuple[int, list[float]]]) -> dict[int, float]:
    """Per quarter the last forecast made before it. `runs` are (start, W), oldest first."""
    result: dict[int, float] = {}
    for start, watts in runs:
        result.update((start + i * SLOT, w) for i, w in enumerate(watts))
    return result
