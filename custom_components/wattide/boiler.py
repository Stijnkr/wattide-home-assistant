"""When the boiler heats.

A boiler keeps its water warm for hours, so its heating can move to the sun or to cheap hours. That
makes it an appliance with one turn a day, which nobody has to tell about: its meter shows it. A
heat pump follows the weather, so that one is only forecast.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime, time
from zoneinfo import ZoneInfo

from .core.measurements import midnight
from .core.planner import SLOT_KWH, Load
from .core.schemas import SLOT
from .engine import Days, Forecast

BOILER = "boiler"
# With panels it heats between these hours, unless someone chooses others.
SUNNY = time(11), time(16)
# A quarter in which it used less than this wasn't really heating.
HEATING_W = 300
# Less than this in a day means nobody uses hot water.
USED_KWH = 0.3
# With this part of a usual day it is warm enough to call it done.
WARM = 0.5
# Its power is learned from this many days.
RECENT = 28 * 86400


@dataclass(frozen=True)
class Boiler:
    load: Load
    # When it began, while it is heating.
    started: int | None = None
    # It had its turn today.
    done: bool = False
    # For how long it heats at full power (seconds).
    takes: int = 0


def find_boiler(
    forecast: Forecast,
    used: Mapping[int, float],
    window: tuple[time | None, time | None],
    tz: ZoneInfo,
    now: int,
    on_for: int = 0,
) -> Boiler | None:
    """`used` is what it took (Wh) per quarter. None when there is nothing to plan.

    With `on_for` it needs that many seconds between the hours of `window`, also when it is hot
    before that."""
    expected = forecast.parts.get(BOILER)
    if not expected:
        return None
    a_day = sum(expected[ts] for ts in forecast.slots[: 86400 // SLOT]) * SLOT_KWH
    heating = sorted(
        w for ts, wh in used.items() if ts >= now - RECENT and (w := _watts(wh)) >= HEATING_W
    )
    if a_day < USED_KWH or not heating:
        return None
    # Its real power: many quarters are only partly on.
    power = heating[int(len(heating) * 0.9)]
    quarters = math.ceil(a_day / (power * SLOT_KWH) - 1e-6)
    # In one go, so that it gets as hot as it does now and nothing has to switch often.
    profile = (*(power,) * (quarters - 1), a_day / SLOT_KWH - power * (quarters - 1))
    spare = max(on_for - quarters * SLOT, 0)
    if length_of(window) < quarters * SLOT + spare:
        window = None, None
    if on_for:
        # A day has a turn of its own, so it ends at midnight at the latest.
        window = window[0] or time(0), _earlier(window[1] or time(0), spare)
    load = Load(BOILER, BOILER, profile, *window, BOILER)

    today = midnight(datetime.fromtimestamp(now, tz).date(), tz)
    takes = quarters * SLOT
    if is_heating(used, now):
        begun = max(used)
        while _watts(used.get(begun - SLOT, 0.0)) >= HEATING_W:
            begun -= SLOT
        # When it takes longer than usual, it is ready soon.
        return Boiler(load, max(begun, forecast.slots[0] - takes + SLOT), takes=takes)
    warm = sum(wh for ts, wh in used.items() if ts >= today) / 1000 >= WARM * a_day
    return Boiler(load, done=warm, takes=takes)


def without(forecast: Forecast) -> Forecast:
    """The forecast of everything else."""
    boiler = forecast.parts[BOILER]
    return replace(
        forecast,
        use={ts: max(w - boiler[ts], 0.0) for ts, w in forecast.use.items()},
        parts={kind: series for kind, series in forecast.parts.items() if kind != BOILER},
    )


def with_plan(others: Forecast, boiler: Boiler, days: Days) -> Forecast:
    """The forecast with the boiler at its planned times."""
    watts = dict.fromkeys(others.slots, 0.0)
    for day in (days.today, days.tomorrow):
        if (advice := day.get(BOILER)) and (advice.running or advice.best):
            start = advice.running[0] if advice.running else advice.best.start
            for i, w in enumerate(boiler.load.profile_w):
                if start + i * SLOT in watts:
                    watts[start + i * SLOT] = w
    return replace(
        others,
        use={ts: w + watts[ts] for ts, w in others.use.items()},
        parts=others.parts | {BOILER: watts},
    )


def is_heating(used: Mapping[int, float], now: int) -> bool:
    """Whether the last reading shows that it is on."""
    last = max(used, default=0)
    return now - last <= 3 * SLOT and _watts(used[last]) >= HEATING_W


def _earlier(clock: time, seconds: int) -> time:
    minutes = (clock.hour * 60 + clock.minute - seconds // 60) % 1440
    return time(minutes // 60, minutes % 60)


def _watts(wh: float) -> float:
    return wh * 3600 / SLOT


def length_of(window: Sequence[time | None]) -> int:
    """Seconds between two clock times. Without one of them it is a day."""
    if None in window:
        return 86400
    opens, closes = (t.hour * 3600 + t.minute * 60 for t in window)
    return (closes - opens) % 86400 or 86400
