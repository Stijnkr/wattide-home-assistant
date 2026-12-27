"""Forecasts solar production and household use per quarter of an hour.

Plain calculations without a database or network, so they are easy to check:

    production = irradiance on the panel x peak power x efficiency x correction

The correction is learned per hour of the day from measured production. That captures
losses, dirt and shade without anyone having to describe them.
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime
from statistics import mean, median
from zoneinfo import ZoneInfo

from .schemas import SLOT, PanelArray

SLOT_HOURS = SLOT / 3600

# Panels lose about 0.35% power per degree above 25 °C; full sun heats the cells to
# roughly 30 °C above the air.
TEMPERATURE_COEFFICIENT = -0.0035
CELL_HEATING = 0.03
SYSTEM_EFFICIENCY = 0.86

# With little to compare, the correction leans to none at all, as if this many kWh went exactly as
# calculated. A hard limit would switch it off in the darkest weeks, and on again in a jump.
OVERALL_PRIOR_KWH = 2.0
# And an hour leans on the overall correction in the same way.
HOUR_PRIOR_KWH = 3.0
CORRECTION_RANGE = (0.2, 1.5)

MIN_LOAD_SAMPLES = 3
MIN_LOAD_DAYS = 2

# What a home used more or less than expected in the past day, it partly does again: a visitor, a
# cold, a week off. In a replay of one home (docs/planning.md) a larger part gained little more, and
# nothing in the most recent months.
CARRIED = 0.2
CARRIED_RANGE = (0.2, 2.0)
MIN_CARRIED_HOURS = 20


@dataclass(frozen=True)
class Weather:
    irradiance: float  # W/m² on the tilted panel, average over the quarter
    temperature: float  # °C


@dataclass(frozen=True)
class Measured:
    import_wh: float
    export_wh: float
    solar_wh: float | None = None


@dataclass(frozen=True)
class Correction:
    overall: float | None = None
    per_hour: Mapping[int, float] = field(default_factory=dict)  # UTC hour -> factor

    def at(self, ts: int) -> float:
        return self.per_hour.get(ts // 3600 % 24, self.overall or 1.0)


def panel_power(panel: PanelArray, weather: Weather) -> float:
    """Expected power (W) of one group of panels, before correction."""
    cell = weather.temperature + CELL_HEATING * weather.irradiance
    warmth = 1 + TEMPERATURE_COEFFICIENT * (cell - 25)
    return max(panel.kwp * weather.irradiance * SYSTEM_EFFICIENCY * warmth, 0.0)


def calculated_solar(
    panels: list[PanelArray], weather: list[Mapping[int, Weather]]
) -> dict[int, float]:
    """W per quarter for all panels together; `weather` holds one series per group."""
    shared = set.intersection(*(set(series) for series in weather))
    return {
        ts: sum(panel_power(p, series[ts]) for p, series in zip(panels, weather, strict=True))
        for ts in sorted(shared)
    }


def learn_correction(
    calculated: Mapping[int, float],
    measured_wh: Mapping[int, float],
    max_w: float = math.inf,
) -> Correction:
    """Compare past calculations with measured production of the same quarters.

    What the inverter (`max_w`) cuts off is no loss of the panels: without that limit here, sunny
    days would teach that cloudy days bring less than they do."""

    def limit(factor: float) -> float:
        return min(max(factor, CORRECTION_RANGE[0]), CORRECTION_RANGE[1])

    expected: dict[int, float] = defaultdict(float)
    actual: dict[int, float] = defaultdict(float)
    for ts, wh in measured_wh.items():
        if calculated.get(ts, 0.0) > 0:
            hour = ts // 3600 % 24
            expected[hour] += min(calculated[ts], max_w) * SLOT_HOURS / 1000
            actual[hour] += wh / 1000
    total = sum(expected.values())
    if not total:
        return Correction()
    overall = limit((sum(actual.values()) + OVERALL_PRIOR_KWH) / (total + OVERALL_PRIOR_KWH))
    return Correction(
        overall,
        {
            hour: limit(
                (actual[hour] + overall * HOUR_PRIOR_KWH) / (expected[hour] + HOUR_PRIOR_KWH)
            )
            for hour in expected
        },
    )


def average_solar_day(
    slots: Iterable[int], measured_wh: Mapping[int, float], tz: ZoneInfo
) -> dict[int, float] | None:
    """The average measured day, for when there is no weather forecast."""
    by_time = defaultdict(list)
    for ts, wh in measured_wh.items():
        by_time[_time_of_day(ts, tz)].append(wh / SLOT_HOURS)
    if not by_time:
        return None
    return {ts: mean(by_time.get(_time_of_day(ts, tz), [0.0])) for ts in slots}


def expected_load(
    slots: Iterable[int], history: Mapping[int, Measured], tz: ZoneInfo, default_w: float
) -> tuple[dict[int, float], bool]:
    """Usual use (W) at the same time on the same kind of day, and whether it was learned.

    The median ignores the odd evening with the oven on, and appliances that run at
    changing times.
    """
    same_kind: dict[tuple[bool, tuple[int, int]], list[float]] = defaultdict(list)
    any_day: dict[tuple[int, int], list[float]] = defaultdict(list)
    for ts, m in history.items():
        if m.solar_wh is None and m.export_wh > 0:
            continue  # own use of solar power is unknown here
        used = m.import_wh - m.export_wh + (m.solar_wh or 0.0)
        if used < 0:
            continue  # production was not measured completely
        watts = used / SLOT_HOURS
        time_of_day = _time_of_day(ts, tz)
        same_kind[(_weekend(ts, tz), time_of_day)].append(watts)
        any_day[time_of_day].append(watts)

    everything = [w for values in any_day.values() for w in values]
    learned = len(everything) >= MIN_LOAD_DAYS * 86400 // SLOT
    fallback = median(everything) if learned else default_w

    def expect(ts: int) -> float:
        time_of_day = _time_of_day(ts, tz)
        for values in (
            same_kind.get((_weekend(ts, tz), time_of_day), []),
            any_day.get(time_of_day, []),
        ):
            if len(values) >= MIN_LOAD_SAMPLES:
                return median(values)
        return fallback

    return {ts: expect(ts) for ts in slots}, learned


def carry_over(
    base: Mapping[int, float], before: Mapping[int, float], used: Mapping[int, float]
) -> dict[int, float]:
    """`base` (W per quarter ahead), moved a little towards how the past day went.

    `before` is what the same calculation says of the past day, and `used` what the home really
    used in it (W per quarter). `base` can be a part of the home, that takes all of the difference.
    """
    known = [ts for ts in before if ts in used]
    day = sorted(base)[: 86400 // SLOT]
    usual = sum(base[ts] for ts in day)
    if len(known) < MIN_CARRIED_HOURS / SLOT_HOURS or usual <= 0:
        return dict(base)
    missed = CARRIED * mean(used[ts] - before[ts] for ts in known)
    factor = 1 + missed * len(day) / usual
    factor = min(max(factor, CARRIED_RANGE[0]), CARRIED_RANGE[1])
    return {ts: w * factor for ts, w in base.items()}


def _time_of_day(ts: int, tz: ZoneInfo) -> tuple[int, int]:
    moment = datetime.fromtimestamp(ts, tz)
    return moment.hour, moment.minute // 15


def _weekend(ts: int, tz: ZoneInfo) -> bool:
    return datetime.fromtimestamp(ts, tz).weekday() >= 5
