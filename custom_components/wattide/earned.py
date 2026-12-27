"""What own solar power and well chosen moments saved, in kWh and euros.

Plain calculations on what was measured, with the prices of now and the rules of 2027: what is fed
in is no longer taken off what is bought.

Each turn of an appliance is laid over the power that was left over that day, once at the moment it
ran and once at every other moment of the day. The average of those is what it would have cost
someone who doesn't look at the sun or the price.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from statistics import mean
from zoneinfo import ZoneInfo

from .core.forecast import SLOT_HOURS, Measured
from .core.measurements import NEARLY_ALL, midnight, period_of
from .core.planner import Load, Prices, is_free, simulate
from .core.schemas import SLOT

# People use their appliances between these hours.
DAY_FROM, DAY_UNTIL = time(7), time(23)
MONTHS = 12
NET_METERING_ENDS = date(2027, 1, 1)


@dataclass(frozen=True)
class Ran:
    """One turn, with the power (W) of each quarter."""

    start: int
    power: tuple[float, ...]

    @property
    def end(self) -> int:
        return self.start + len(self.power) * SLOT


@dataclass(frozen=True)
class Gain:
    """What the moment of a turn saved (EUR), and what the best one of that day would have."""

    day: date
    saved: float
    most: float


def turns_of(used: Mapping[int, float], least_wh: float, pause: int = 0) -> list[Ran]:
    """The turns that a meter shows. `used` has Wh per quarter, and a silence of `pause` quarters
    is part of a programme."""
    found: list[list[int]] = []
    for ts in sorted(used):
        if used[ts] < least_wh:
            continue
        if found and ts - found[-1][1] <= pause * SLOT:
            found[-1][1] = ts + SLOT
        else:
            found.append([ts, ts + SLOT])
    return [
        Ran(start, tuple(used.get(ts, 0.0) / SLOT_HOURS for ts in range(start, end, SLOT)))
        for start, end in found
    ]


def gain_of(
    load: Load, ran: Ran, history: Mapping[int, Measured], prices: Prices, tz: ZoneInfo
) -> Gain | None:
    """None when that day has too few readings or prices, or the turn takes all day."""
    day = datetime.fromtimestamp(ran.start, tz).date()
    opens, closes = (int(datetime.combine(day, t, tz).timestamp()) for t in (DAY_FROM, DAY_UNTIL))
    slots = range(min(opens, ran.start), max(closes, ran.end), SLOT)
    known = sum(ts in history for ts in slots)
    if known < NEARLY_ALL * len(slots) or any(ts not in prices for ts in slots):
        return None
    own = {ran.start + i * SLOT: w for i, w in enumerate(ran.power)}

    def spare(ts: int) -> float:
        """The sun (W) that the rest of the home left over."""
        if (m := history.get(ts)) is None:
            return 0.0
        left = own.get(ts, 0.0) - (m.import_wh - m.export_wh) / SLOT_HOURS
        # The power of a turn can be an estimate, and that must not make sun at night.
        return min(max(left, 0.0), (m.solar_wh or 0.0) / SLOT_HOURS)

    surplus = {ts: spare(ts) for ts in slots}
    free = {ts for ts in slots if is_free(load, ts, tz)}

    def cost(start: int) -> float:
        return simulate(ran.power, slots, slots.index(start), surplus, free, prices).cost

    others = [cost(ts) for ts in range(opens, closes - len(ran.power) * SLOT + 1, SLOT)]
    if not others:
        return None
    real, usual = cost(ran.start), mean(others)
    return Gain(day, usual - real, usual - min(real, *others))


@dataclass
class Sun:
    """Energy in kWh."""

    solar: float = 0.0
    direct: float = 0.0
    worth: float = 0.0  # what buying `direct` would have cost
    quarters: int = 0


def sun_per_day(
    history: Mapping[int, Measured], prices: Prices | None, tz: ZoneInfo
) -> dict[date, Sun]:
    days: dict[date, Sun] = defaultdict(Sun)
    for ts, m in history.items():
        if m.solar_wh is None or (prices is not None and ts not in prices):
            continue
        day = days[datetime.fromtimestamp(ts, tz).date()]
        direct = min(max(m.solar_wh - m.export_wh, 0.0), m.solar_wh) / 1000
        day.solar += m.solar_wh / 1000
        day.direct += direct
        day.quarters += 1
        if prices is not None:
            day.worth += direct * prices[ts][0]
    return dict(days)


def _sum_of(
    days: Mapping[date, Sun], first: date, end: date, tz: ZoneInfo, priced: bool
) -> dict | None:
    """None when a part of the period is missing, because then a total says too little."""
    here = [sun for day, sun in days.items() if first <= day < end]
    quarters = (midnight(end, tz) - midnight(first, tz)) / SLOT
    if not here or sum(sun.quarters for sun in here) < NEARLY_ALL * quarters:
        return None
    return {
        "solar": round(sum(sun.solar for sun in here), 2),
        "direct": round(sum(sun.direct for sun in here), 2),
        "worth": round(sum(sun.worth for sun in here), 2) if priced else None,
    }


def earned(
    turns: Iterable[tuple[Load, Sequence[Ran]]],
    history: Mapping[int, Measured],
    prices: Prices | None,
    tz: ZoneInfo,
    since: int,
    today: date,
    has_panels: bool,
) -> dict:
    """Everything until `today`. Turns count from `since`, when Wattide came."""
    until = midnight(today, tz)
    history = {ts: m for ts, m in history.items() if ts < until}
    sun = sun_per_day(history, prices, tz) if has_panels else {}
    gains: list[Gain] = []
    appliances = []
    for load, series in turns:
        if prices is None:
            break
        mine = [
            gain
            for ran in series
            if ran.start >= since and ran.end <= until
            if (gain := gain_of(load, ran, history, prices, tz))
        ]
        if not mine:
            continue
        gains += mine
        appliances.append(
            {
                "name": load.name,
                "kind": load.kind,
                "turns": len(mine),
                "days": len({gain.day for gain in mine}),
                "saved": round(sum(gain.saved for gain in mine), 2),
            }
        )

    def row(name: str, first: date, end: date) -> dict | None:
        end = min(end, today)
        if first >= end:
            return None
        found = _sum_of(sun, first, end, tz, prices is not None)
        here = [gain.saved for gain in gains if first <= gain.day < end]
        if not found and not here:
            return None
        return {"period": name, "sun": found, "saved": round(sum(here), 2) if here else None}

    week, month = (period_of(today, of)[0] for of in ("week", "month"))
    rows = [
        row("this_week", week, today),
        row("last_week", week - timedelta(days=7), week),
        row("this_month", month, today),
        row("last_month", period_of(month - timedelta(days=1), "month")[0], month),
    ]
    months = []
    first = month
    for _ in range(MONTHS):
        first, end = period_of(first - timedelta(days=1), "month")
        if found := _sum_of(sun, first, end, tz, prices is not None):
            months.append({"month": f"{first:%Y-%m}", **found})
    return {
        "since": since,
        "until": until,
        "priced": prices is not None,
        "saved": round(sum(gain.saved for gain in gains), 2),
        "most": round(sum(gain.most for gain in gains), 2),
        "appliances": sorted(appliances, key=lambda one: -one["saved"]),
        "periods": [one for one in rows if one],
        "months": months[::-1],
        # Until then feeding in was worth as much as buying, so the real amounts were lower.
        "net_metering": has_panels and bool(sun) and min(sun) < NET_METERING_ENDS,
    }
