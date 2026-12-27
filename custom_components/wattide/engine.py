"""The forecast of one home from plain series, without a database.

The same steps as `make_forecast` and `loads.py` in the backend, which need its database.
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from .core.demand import Habit, HeatPump, doubtful, learn_habit, learn_heat_pump, smooth
from .core.forecast import (
    Measured,
    average_solar_day,
    calculated_solar,
    carry_over,
    expected_load,
    learn_correction,
)
from .core.measurements import midnight, use_w
from .core.meters import HOUR
from .core.planner import LONGEST_WAIT, Advice, Load, Prices, plan
from .core.schemas import SLOT, PanelArray
from .core.weather import PAST_DAYS, WeatherService, WeatherUnavailable

HOURS_AHEAD = 48
LOAD_DAYS = 28
LEARN_DAYS = 365
REST_DAYS = 3
SOLAR_DAYS = 7
BASE_LOAD_W = 250.0  # until there are enough measurements


@dataclass(frozen=True)
class Learned:
    model: Habit | HeatPump
    doubted: set[int]  # hours that say nothing, because the device wasn't measured


@dataclass(frozen=True)
class Forecast:
    slots: list[int]
    solar: dict[int, float]  # W
    use: dict[int, float]
    use_learned: bool
    parts: dict[str, dict[int, float]]  # devices that are forecast apart
    source: str  # of the sun: "weather", "history", "none" or "no_panels"

    @property
    def surplus(self) -> dict[int, float]:
        return {ts: max(self.solar[ts] - self.use[ts], 0.0) for ts in self.slots}


def learn(
    kind: str,
    quarters: Mapping[int, float],
    weather: WeatherService,
    place: tuple[float, float],
    tz: ZoneInfo,
    now: int,
) -> Learned | None:
    """What a device uses. Once a day is enough."""
    parts = defaultdict(list)
    for ts, wh in quarters.items():
        if now - LEARN_DAYS * 86400 <= ts < now // HOUR * HOUR:
            parts[ts // HOUR * HOUR].append(wh)
    used = {ts: sum(p) for ts, p in sorted(parts.items()) if len(p) == HOUR // SLOT}
    if kind == "heat_pump":
        outside = weather.past_temperatures(*place, LEARN_DAYS + 7)
        doubted = doubtful(used, smooth(outside, 24))
        known = {ts: wh for ts, wh in used.items() if ts not in doubted}
        model = learn_heat_pump(known, outside, tz)
    else:
        doubted = doubtful(used)
        model = learn_habit({ts: wh for ts, wh in used.items() if ts not in doubted}, tz)
    return model and Learned(model, doubted)


def make_forecast(
    history: Mapping[int, Measured],
    loads: Mapping[str, Mapping[int, float]],
    learned: Mapping[str, Learned | None],
    panels: list[PanelArray],
    inverter_max_w: float | None,
    weather: WeatherService,
    place: tuple[float, float],
    tz: ZoneInfo,
    now: int,
) -> Forecast:
    first = math.ceil(now / SLOT) * SLOT
    slots = [first + i * SLOT for i in range(HOURS_AHEAD * 3600 // SLOT)]
    # The past day is forecast as well, to see how far off that was.
    past = list(range(first - 86400, first, SLOT))
    every = past + slots
    used = {ts: w for ts in past if ts in history and (w := use_w(history[ts])) is not None}

    def ahead(base: dict[int, float], whole: dict[int, float]) -> dict[int, float]:
        return carry_over({ts: base[ts] for ts in slots}, {ts: whole[ts] for ts in past}, used)

    use, use_learned = expected_load(every, history, tz, BASE_LOAD_W)
    use = ahead(use, use) if use_learned else {ts: use[ts] for ts in slots}
    parts = _expect_devices(learned, weather, place, every, tz)
    if parts:
        rest = _expect_rest(history, loads, learned, parts, every, tz)
        if rest is None:  # until that is known, everything together says more
            parts = {}
        else:
            whole = {ts: rest[ts] + sum(p[ts] for p in parts.values()) for ts in every}
            rest = ahead(rest, whole)
            parts = {kind: {ts: p[ts] for ts in slots} for kind, p in parts.items()}
            use = {ts: rest[ts] + sum(p[ts] for p in parts.values()) for ts in slots}
            use_learned = True

    if not panels:
        nothing = dict.fromkeys(slots, 0.0)
        return Forecast(slots, nothing, use, use_learned, parts, "no_panels")

    def measured_solar(days: int) -> dict[int, float]:
        since = now - days * 86400
        return {
            ts: m.solar_wh for ts, m in history.items() if ts >= since and m.solar_wh is not None
        }

    source = "weather"
    try:
        calculated = calculated_solar(panels, [weather.get(*place, p) for p in panels])
        if not all(ts in calculated for ts in slots):
            raise WeatherUnavailable("incomplete")
        limit = inverter_max_w or math.inf
        correction = learn_correction(calculated, measured_solar(PAST_DAYS), limit)
        solar = {ts: min(calculated[ts] * correction.at(ts), limit) for ts in slots}
    except WeatherUnavailable:
        solar = average_solar_day(slots, measured_solar(SOLAR_DAYS), tz)
        source = "history" if solar else "none"
    return Forecast(slots, solar or dict.fromkeys(slots, 0.0), use, use_learned, parts, source)


def _expect_devices(learned, weather, place, slots, tz) -> dict[str, dict[int, float]]:
    hours = sorted({ts // HOUR * HOUR for ts in slots})
    parts = {}
    for kind, learnt in learned.items():
        if learnt is None:
            continue
        if isinstance(learnt.model, HeatPump):
            try:
                outside = weather.temperatures(*place)
            except WeatherUnavailable:
                continue
            if not all(ts in outside for ts in hours):
                continue
            watts = learnt.model.expect(hours, outside, tz)
        else:
            watts = learnt.model.expect(hours, tz)
        parts[kind] = {ts: watts[ts // HOUR * HOUR] for ts in slots}
    return parts


def _expect_rest(history, loads, learned, parts, slots, tz) -> dict[int, float] | None:
    quarters = defaultdict(list)
    for ts, m in history.items():
        if m.solar_wh is None and m.export_wh > 0:
            continue
        if any(ts // HOUR * HOUR in learned[kind].doubted for kind in parts):
            continue
        if all(ts in loads[kind] for kind in parts):
            house = m.import_wh - m.export_wh + (m.solar_wh or 0.0)
            quarters[ts // HOUR * HOUR].append(house - sum(loads[kind][ts] for kind in parts))
    hourly = {ts: max(sum(q), 0.0) for ts, q in quarters.items() if len(q) == HOUR // SLOT}
    model = learn_habit(hourly, tz, min_days=REST_DAYS)
    return model and model.expect(slots, tz)


def running_until(load: Load, started: int | None) -> int | None:
    """The end of the programme that someone last started."""
    return None if started is None else started + len(load.profile_w) * SLOT


def advise(
    loads: Sequence[Load],
    started: Mapping[str, int],
    forecast: Forecast,
    slots: Sequence[int],
    starts: int,
    tz: ZoneInfo,
    now: int,
    later: bool = False,
    prices: Prices | None = None,
) -> dict[str, Advice]:
    """`slots` begin now, or on a `later` day, and only the first `starts` can be a start."""
    if forecast.source == "none":
        return {}  # without any idea of the sun this would only look like advice
    surplus = forecast.surplus
    ends = {load.id: running_until(load, started.get(load.id)) for load in loads}
    running, waiting = {}, []
    for load in loads:
        begun, end = started.get(load.id), ends[load.id]
        if end is None or end <= now:
            waiting.append(load)
            continue
        # What it still uses is not there for the others.
        for ts in forecast.slots:
            quarter = (ts - begun) // SLOT
            if quarter < len(load.profile_w):
                surplus[ts] = max(surplus[ts] - load.profile_w[quarter], 0.0)
        if later:
            waiting.append(load)  # it can have another turn on a later day
        else:
            running[load.id] = Advice(load, "running", running=(begun, end))

    finished = {}
    for load in waiting:
        end = ends.get(load.after)
        # Unless it already had its turn, or the wait was so long that it isn't coming.
        since = slots[0] - (0 if later else LONGEST_WAIT)
        if end and end >= since and started.get(load.id, 0) < started[load.after]:
            finished[load.id] = end
    planned = plan(waiting, slots, surplus, tz, starts, finished, prices)
    if forecast.source == "no_panels":
        planned = [replace(a, reason="any_time") if a.reason == "low_solar" else a for a in planned]
    return running | {advice.load.id: advice for advice in planned}


@dataclass(frozen=True)
class Days:
    """The best start in the next 24 hours, and that of today and tomorrow as if each is the only
    day: for whoever can't wait, and for whoever can."""

    soon: dict[str, Advice]
    today: dict[str, Advice]
    tomorrow: dict[str, Advice]


def advise_days(
    loads: Sequence[Load],
    started: Mapping[str, int],
    forecast: Forecast,
    tz: ZoneInfo,
    now: int,
    prices: Prices | None = None,
) -> Days:
    today: date = datetime.fromtimestamp(now, tz).date()
    split = midnight(today + timedelta(days=1), tz)
    end = midnight(today + timedelta(days=2), tz)
    slots = forecast.slots
    later = [ts for ts in slots if ts >= split]

    def ask(slots: Sequence[int], starts: int, later: bool = False) -> dict[str, Advice]:
        return advise(loads, started, forecast, slots, starts, tz, now, later, prices)

    tomorrow = ask(later, sum(ts < end for ts in later), True)
    return Days(
        ask(slots, 86400 // SLOT),
        ask(slots, sum(ts < split for ts in slots)),
        {
            # Midnight is not "now" yet. Only free hours or a low price can make it the best time.
            of: replace(a, reason="free_hours" if a.load.free else "cheaper")
            if a.reason == "start_now"
            else a
            for of, a in tomorrow.items()
        },
    )
