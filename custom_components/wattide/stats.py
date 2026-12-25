"""Where the power of the past week came from and went to. Plain sums, without a forecast."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta
from statistics import median
from zoneinfo import ZoneInfo

from .core.forecast import SLOT_HOURS, Measured
from .core.measurements import NEARLY_ALL, add_up, midnight, use_w
from .core.schemas import SLOT

DAYS = 7
# A few quiet hours tell more about what is always on than a single quarter.
QUIET = 12


def past_days(
    history: Mapping[int, Measured],
    loads: Mapping[str, Mapping[int, float]],
    tz: ZoneInfo,
    now: int,
) -> list[dict]:
    """The past seven days, the oldest first (kWh). Days that miss a part are left out."""
    today = datetime.fromtimestamp(now, tz).date()
    found = []
    for i in range(DAYS, 0, -1):
        start, end = (midnight(today - timedelta(days=i - n), tz) for n in (0, 1))
        slots = range(start, end, SLOT)
        readings = [history[ts] for ts in slots if ts in history]
        totals = add_up(readings)
        if len(readings) - totals.without_solar < NEARLY_ALL * len(slots):
            continue
        parts = {}
        for kind, used in loads.items():
            known = [used[ts] for ts in slots if ts in used]
            if len(known) >= NEARLY_ALL * len(slots):
                parts[kind] = round(sum(known) / 1000, 3)
        found.append(
            {
                "start": start,
                "use": round(totals.use_wh / 1000, 3),
                "solar": round(totals.solar_wh / 1000, 3),
                "direct": round(totals.direct_wh / 1000, 3),
                "parts": parts,
            }
        )
    return found


def always_on(
    history: Mapping[int, Measured],
    loads: Mapping[str, Mapping[int, float]],
    tz: ZoneInfo,
    now: int,
) -> float | None:
    """What the home uses (W) when nobody does anything, without heat pump and boiler."""
    today = datetime.fromtimestamp(now, tz).date()
    nights = []
    for i in range(DAYS):
        start, end = (midnight(today - timedelta(days=i + 1 - n), tz) for n in (0, 1))
        rest = []
        for ts in range(start, end, SLOT):
            if ts not in history or (use := use_w(history[ts])) is None:
                continue
            if any(ts not in used for used in loads.values()):
                continue
            rest.append(max(use - sum(used[ts] for used in loads.values()) / SLOT_HOURS, 0.0))
        if len(rest) * SLOT >= NEARLY_ALL * (end - start):
            nights.append(sum(sorted(rest)[:QUIET]) / QUIET)
    return median(nights) if len(nights) >= 3 else None
