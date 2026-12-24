"""Finds the start time that needs the least power from the grid.

For every possible start the use of the appliance is laid over the expected solar
surplus. What the surplus can't cover comes from the grid:

    grid(s) = sum over t of max(0, appliance[t - s] - surplus[t])

Some contracts give the power of an appliance for free at fixed hours. Those hours are
certain and the sun is not, so then the least use outside them wins, and after that the sun.

Trying every quarter of an hour is exact for one appliance and easy to explain. Several
appliances are planned one by one, largest first, and each takes its share of the
surplus, so the same sunshine is never promised twice. Those with free hours come last,
because the sun saves them the least. That order is a rule of thumb and not always the
best combination.

When the price of power changes during the day, the same is done with money instead of kWh.
Power from the grid costs what it costs then, and power from the sun what feeding it in
would have brought:

    cost(s) = sum over t of short(t) x buy(t) + sun(t) x sell(t)

A dryer comes after the washing machine. Those two are planned together, over all pairs of
starts, because the best time for the one can be a bad time for the other.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence, Set
from dataclasses import dataclass, replace
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from .schemas import SLOT

SLOT_KWH = SLOT / 3600 / 1000  # kWh per W during one slot

# Differences below this are smaller than the forecast can tell apart.
SAME_KWH = 0.05
SAME_COST = 0.02
# What a kWh from the grid costs and what a kWh fed in brings, per slot.
Prices = Mapping[int, tuple[float, float]]
# With less than this from the sun, waiting for it hardly helps.
LOW_SOLAR_SHARE = 0.1
# Wet laundry shouldn't wait longer than this for the dryer.
LONGEST_WAIT = 3 * 3600

# Rough shape of a programme: (share of the time, share of the energy). Heating water
# takes most of the energy in short bursts. An own `profile_w` is more precise.
SHAPES: dict[str, tuple[tuple[float, float], ...]] = {
    "washing_machine": ((0.35, 0.75), (0.65, 0.25)),
    "dishwasher": ((0.25, 0.45), (0.4, 0.08), (0.2, 0.42), (0.15, 0.05)),
}
FLAT = ((1.0, 1.0),)


@dataclass(frozen=True)
class Load:
    """A programme that runs from start to finish without a break."""

    id: str
    name: str
    profile_w: tuple[float, ...]
    earliest_start: time | None = None
    ready_by: time | None = None
    kind: str = "other"
    # Local times between which its power costs nothing. May cross midnight.
    free: tuple[time, time] | None = None
    # The appliance that has to be finished first.
    after: str | None = None


@dataclass(frozen=True)
class Run:
    start: int
    end: int
    solar_kwh: float
    grid_kwh: float
    # Surplus left over (kWh): room for the sun to disappoint.
    margin_kwh: float
    # The part of `grid_kwh` outside the free hours of the appliance.
    paid_kwh: float
    # What it uses outside those hours, from the sun as well.
    outside_kwh: float
    # What it costs, when prices are known.
    cost: float | None = None

    @property
    def solar_share(self) -> float:
        return self.solar_kwh / (self.solar_kwh + self.grid_kwh)


@dataclass(frozen=True)
class Advice:
    load: Load
    # "more_solar", "free_hours", "start_now", "low_solar", "no_window", "running", or "before_next"
    # when only the appliance after it needs this time. When prices change during the day also
    # "cheaper", and "any_time" when they hardly differ.
    reason: str
    best: Run | None = None
    latest_start: int | None = None
    if_started_now: Run | None = None
    # Start and end of a programme that is going on now.
    running: tuple[int, int] | None = None
    # The appliance before it runs or ran just now, so this can't wait for another day.
    follows_run: bool = False
    # What it costs less than on average over all starts that its times allow.
    saves: float | None = None


def programme(kind: str, duration_min: int, energy_kwh: float) -> tuple[float, ...]:
    """Average power (W) per quarter for a programme of this length and energy."""

    def used_until(moment: float) -> float:
        used = 0.0
        for length, share in SHAPES.get(kind, FLAT):
            used += share * min(max(moment / length, 0.0), 1.0)
            moment -= length
        return used

    step = SLOT / 60 / duration_min
    return tuple(
        (used_until(min((i + 1) * step, 1.0)) - used_until(i * step)) * energy_kwh / SLOT_KWH
        for i in range(math.ceil(duration_min * 60 / SLOT))
    )


def in_window(load: Load, start: int, end: int, tz: ZoneInfo) -> bool:
    if load.earliest_start is None and load.ready_by is None:
        return True
    opens = load.ready_by if load.earliest_start is None else load.earliest_start
    closes = opens if load.ready_by is None else load.ready_by
    first = datetime.fromtimestamp(start, tz).date()
    for day in (first - timedelta(days=1), first):
        last = day if closes > opens else day + timedelta(days=1)
        if (
            datetime.combine(day, opens, tz).timestamp() <= start
            and end <= datetime.combine(last, closes, tz).timestamp()
        ):
            return True
    return False


def is_free(load: Load, ts: int, tz: ZoneInfo) -> bool:
    """Whether the whole quarter that starts at `ts` is in the free hours."""
    return load.free is not None and in_window(
        Load(load.id, load.name, (), *load.free), ts, ts + SLOT, tz
    )


def simulate(
    profile: Sequence[float],
    slots: Sequence[int],
    first: int,
    surplus: Mapping,
    free: Set[int] = frozenset(),
    prices: Prices | None = None,
) -> Run:
    solar = grid = margin = paid = outside = cost = 0.0
    for offset, watts in enumerate(profile):
        ts = slots[first + offset]
        available = max(surplus[ts], 0.0)
        sun = min(watts, available) * SLOT_KWH
        solar += sun
        short = max(watts - available, 0.0) * SLOT_KWH
        grid += short
        if ts not in free:
            paid += short
            outside += watts * SLOT_KWH
            if prices:
                buy, sell = prices[ts]
                cost += short * buy + sun * sell
        margin += max(available - watts, 0.0) * SLOT_KWH
    end = slots[first] + len(profile) * SLOT
    return Run(slots[first], end, solar, grid, margin, paid, outside, cost if prices else None)


@dataclass(frozen=True)
class Options:
    """The runs of one appliance that its times allow, in order of time."""

    load: Load
    runs: list[Run]
    # Whether the free hours can be used, given those times.
    uses_free: bool
    if_started_now: Run
    # Whether the price changes during the day, so that money decides and not kWh.
    by_cost: bool = False

    def burden(self, run: Run) -> float:
        """What to keep low, in steps of 1 that are too small to tell apart."""
        return run.cost / SAME_COST if self.by_cost else run.grid_kwh / SAME_KWH

    def certain(self, run: Run) -> float:
        """What surely costs money: the use outside the free hours."""
        return run.outside_kwh if self.uses_free else 0.0


def _options(
    load: Load,
    slots: Sequence[int],
    surplus: Mapping[int, float],
    tz: ZoneInfo,
    starts: int | None,
    between: tuple[int, int] | None = None,
    prices: Prices | None = None,
) -> Options | None:
    """`between` has the first and last start that another appliance leaves open."""
    free = {ts for ts in slots if is_free(load, ts, tz)}
    count = len(slots) - len(load.profile_w) + 1
    if starts is not None:
        count = min(count, starts)
    runs = [simulate(load.profile_w, slots, i, surplus, free, prices) for i in range(count)]
    allowed = [
        r
        for r in runs
        if in_window(load, r.start, r.end, tz)
        and (between is None or between[0] <= r.start <= between[1])
    ]
    if not allowed:
        return None
    outside = [r.outside_kwh for r in allowed]
    by_cost = prices is not None and len({prices[ts] for ts in slots}) > 1
    return Options(load, allowed, max(outside) - min(outside) >= SAME_KWH, runs[0], by_cost)


def _choose(options: Sequence[Options], choices: Sequence[tuple[Run, ...]]) -> tuple[Run, ...]:
    """The best of `choices`, which have one run for each of `options`, in order of time."""

    def certain(runs: tuple[Run, ...]) -> float:
        return sum(o.certain(r) for o, r in zip(options, runs, strict=True))

    def burden(runs: tuple[Run, ...]) -> float:
        return sum(o.burden(r) for o, r in zip(options, runs, strict=True))

    least = min(map(certain, choices))
    good = [c for c in choices if certain(c) <= least + 1e-6]
    least = min(map(burden, good))
    if not any(o.uses_free for o in options) and max(map(burden, good)) - least < 1:
        # Any time is as good, on a grey day usually: don't pretend to be precise.
        return choices[0]
    # Of equally good starts, take the one where the sun may disappoint the most.
    good = [c for c in good if burden(c) <= least + 1e-5]
    return max(good, key=lambda c: (round(sum(r.margin_kwh for r in c), 6), -c[0].start))


def _explain(options: Options, best: Run, now: int, last: int | None = None) -> Advice:
    """Why this run, and how much later is as good, up to the start `last`."""
    # Together with another appliance the free hours can turn out to be of no use after all.
    most = max(r.outside_kwh for r in options.runs)
    uses_free = options.uses_free and most - best.outside_kwh >= SAME_KWH
    latest = best.start
    for run in options.runs:
        if uses_free:
            as_good = run.outside_kwh <= best.outside_kwh + 1e-6
        else:
            as_good = options.burden(run) <= options.burden(best) + 1
        if run.start == latest + SLOT and as_good and (last is None or run.start <= last):
            latest = run.start
    if options.by_cost and not uses_free:
        gains = max(map(options.burden, options.runs)) - options.burden(best) >= 1
        sunny = best.solar_share >= LOW_SOLAR_SHARE and best.solar_kwh + SAME_KWH >= max(
            r.solar_kwh for r in options.runs
        )
        if not gains:
            reason = "any_time"
        elif best.start == now:
            reason = "start_now"
        else:
            reason = "more_solar" if sunny else "cheaper"
    elif best.solar_share < LOW_SOLAR_SHARE and not uses_free:
        reason = "low_solar"
    elif best.start == now:
        reason = "start_now"
    elif uses_free:
        reason = "free_hours"
    else:
        reason = "more_solar"
    saves = None
    if best.cost is not None:
        saves = sum(r.cost for r in options.runs) / len(options.runs) - best.cost
    return Advice(options.load, reason, best, latest, options.if_started_now, saves=saves)


def _pairs(first: Options, second: Options) -> list[tuple[Run, Run]]:
    return [
        (a, b) for a in first.runs for b in second.runs if a.end <= b.start <= a.end + LONGEST_WAIT
    ]


def plan(
    loads: Sequence[Load],
    slots: Sequence[int],
    surplus: Mapping[int, float],
    tz: ZoneInfo,
    starts: int | None = None,
    finished: Mapping[str, int] | None = None,
    prices: Prices | None = None,
) -> list[Advice]:
    """Advice per load, in the given order. `slots` are consecutive and start now.

    Only the first `starts` of them can be a start time, by default all. `finished` tells when
    the appliance that a load waits for is done, for those that already run or ran. Without
    `prices` every kWh from the grid is as bad."""
    remaining = dict(surplus)
    advice: dict[str, Advice] = {}
    finished = finished or {}
    known = {load.id: load for load in loads}
    # Each unit is planned at once: an appliance, or two that follow each other.
    units: list[tuple[Load, ...]] = []
    for load in loads:
        if load.after in known and load.id not in finished:
            units.append((known[load.after], load))
    paired = {load.id for unit in units for load in unit}
    units += [(load,) for load in loads if load.id not in paired]

    def order(unit: tuple[Load, ...]) -> tuple[bool, float]:
        return any(x.free for x in unit), -sum(sum(x.profile_w) for x in unit)

    def settle(found: Options, best: Run, last: int | None = None) -> None:
        advice[found.load.id] = _explain(found, best, slots[0], last)
        first = slots.index(best.start)
        size = len(found.load.profile_w)
        for ts, watts in zip(slots[first : first + size], found.load.profile_w, strict=True):
            remaining[ts] = max(remaining[ts] - watts, 0.0)

    def alone(load: Load) -> None:
        done = finished.get(load.id)
        between = None if done is None else (done, done + LONGEST_WAIT)
        found = _options(load, slots, remaining, tz, starts, between, prices)
        if found is None:
            advice[load.id] = Advice(load, "no_window")
        else:
            settle(found, *_choose([found], [(run,) for run in found.runs]))

    for unit in sorted(units, key=order):
        if len(unit) == 1:
            alone(*unit)
            continue
        both = [_options(load, slots, remaining, tz, starts, prices=prices) for load in unit]
        pairs = _pairs(*both) if all(both) else []
        if not pairs:
            alone(unit[0])
            advice[unit[1].id] = Advice(unit[1], "no_window")
            continue
        first, second = _choose(both, pairs)
        settle(both[0], first, second.start - (first.end - first.start))
        settle(both[1], second, first.end + LONGEST_WAIT)
        before, after = (advice[load.id] for load in unit)
        # Unless it has a good reason of its own, more than a few minutes of free power.
        idle = "low_solar", "any_time"
        poor = before.reason in idle or (
            before.reason == "free_hours" and before.best.paid_kwh > before.best.grid_kwh / 2
        )
        if poor and after.reason not in idle:
            advice[unit[0].id] = replace(before, reason="before_next")
    return [replace(advice[load.id], follows_run=load.id in finished) for load in loads]
