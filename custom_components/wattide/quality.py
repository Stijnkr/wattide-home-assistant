"""How good the forecasts are a day ahead.

The same comparison as `quality.py` of the backend: each day with the last forecast from before it
began, and next to it how far off "like the day before" would have been.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from statistics import mean
from zoneinfo import ZoneInfo

from .core.forecast import SLOT_HOURS, Measured
from .core.measurements import NEARLY_ALL, midnight, use_w
from .core.schemas import SLOT
from .engine import Forecast

DAYS = 14
ENOUGH_DAYS = 7
DAY = 86400
GOOD = {"solar": 0.3, "use": 0.2, "heat_pump": 0.3, "boiler": 0.25}
GOOD_KWH = 0.5

# Day -> part -> W per quarter, as it was forecast the evening before.
Saved = Mapping[str, Mapping[str, list[int]]]


@dataclass(frozen=True)
class Quality:
    days: int
    measured_kwh: float  # per day
    error_kwh: float
    day_before_error_kwh: float
    limit_kwh: float
    good: bool | None  # None while there are too few days


def day_ahead(
    forecast: Forecast, tz: ZoneInfo, now: int
) -> tuple[str, dict[str, list[int]]] | None:
    """What to keep of a forecast: the whole of tomorrow."""
    if forecast.source == "none":
        return None
    day = datetime.fromtimestamp(now, tz).date() + timedelta(days=1)
    slots = _quarters(day, tz)
    series = dict(forecast.parts)
    if forecast.source != "no_panels":
        series["solar"] = forecast.solar
    # The fixed base load is a guess, which readings can't prove right or wrong.
    if forecast.use_learned:
        series["use"] = forecast.use
    return day.isoformat(), {of: [round(w[ts]) for ts in slots] for of, w in series.items()}


def judge(
    saved: Saved,
    history: Mapping[int, Measured],
    loads: Mapping[str, Mapping[int, float]],
    tz: ZoneInfo,
    now: int,
) -> dict[str, Quality]:
    today = datetime.fromtimestamp(now, tz).date()
    measured = {
        "solar": {ts: m.solar_wh for ts, m in history.items() if m.solar_wh is not None},
        "use": {ts: w * SLOT_HOURS for ts, m in history.items() if (w := use_w(m)) is not None},
        **loads,
    }
    found = {}
    for of, series in measured.items():
        days = []
        for i in range(-DAYS, 0):
            day = today + timedelta(days=i)
            watts = saved.get(day.isoformat(), {}).get(of)
            if watts and (compared := _compare(day, watts, series, tz)):
                days.append(compared)
        if not days:
            continue
        real = mean(m for _, m, _ in days)
        error = mean(abs(e - m) for e, m, _ in days)
        before = mean(abs(b - m) for _, m, b in days)
        limit = max(GOOD[of] * real, GOOD_KWH)
        good = error <= limit and error <= before if len(days) >= ENOUGH_DAYS else None
        found[of] = Quality(len(days), real, error, before, limit, good)
    return found


def _compare(
    day: date, watts: list[int], series: Mapping[int, float], tz: ZoneInfo
) -> tuple[float, float, float] | None:
    """Expected, measured and the day before, in kWh over the quarters that have a reading."""
    slots = _quarters(day, tz)
    if len(watts) != len(slots):  # saved with another time zone
        return None
    both = [(ts, w * SLOT_HOURS) for ts, w in zip(slots, watts, strict=True) if ts in series]
    before = [series[ts - DAY] for ts, _ in both if ts - DAY in series]
    if len(both) < NEARLY_ALL * len(slots) or len(before) < NEARLY_ALL * len(both):
        return None
    return (
        sum(wh for _, wh in both) / 1000,
        sum(series[ts] for ts, _ in both) / 1000,
        mean(before) * len(both) / 1000,
    )


def _quarters(day: date, tz: ZoneInfo) -> range:
    return range(midnight(day, tz), midnight(day + timedelta(days=1), tz), SLOT)
