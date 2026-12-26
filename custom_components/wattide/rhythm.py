"""On which day an appliance has its turn.

The planner finds the best time of a day for everything that may run. This decides what may: a home
doesn't wash every day, and some don't want to wash and dry on the same one.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from .core.planner import Load, Prices
from .core.schemas import SLOT
from .engine import Days, Forecast, advise_days

# After this many days nobody is waiting for the dryer any more.
DRY_WITHIN = 3
# How long an appliance may be silent in the middle of its programme.
PAUSE = 2
# Less than this (Wh per quarter) is a display or a light.
STANDBY = 5
WEEKS = 4


@dataclass(frozen=True)
class Habit:
    # Turns per week, or None when any day is fine.
    per_week: float | None = None
    # The appliance that has its turn on an earlier day than this one.
    day_after: str | None = None


@dataclass(frozen=True)
class Wait:
    """Why an appliance has no turn on a day."""

    # "after_first": a day after the other one, "other_first": the other one has this day,
    # "not_yet": it had its turn not long ago, "done": a boiler that is warm,
    # or "skipped" by someone.
    reason: str
    until: date | None = None


@dataclass(frozen=True)
class Turns:
    days: Days
    # Day ("today" or "tomorrow") -> appliance -> why not.
    waits: Mapping[str, Mapping[str, Wait]] = field(default_factory=dict)


def runs_of(load: Load, used: Mapping[int, float]) -> list[tuple[int, float]]:
    """The turns that the meter of an appliance shows: when it started and the energy (Wh)."""
    found: list[list] = []
    for ts in sorted(used):
        if used[ts] < STANDBY:
            continue
        if found and ts - found[-1][1] <= PAUSE * SLOT:
            found[-1][1] = ts + SLOT
            found[-1][2] += used[ts]
        else:
            found.append([ts, ts + SLOT, used[ts]])
    usual = sum(load.profile_w) * SLOT / 3600
    # Emptying the drum or checking the door is not a turn.
    return [(start, wh) for start, _, wh in found if wh >= 0.2 * usual]


def measured_per_week(runs: Sequence[tuple[int, float]], used: Mapping, now: int) -> float | None:
    """How often it runs, once its meter has told that for two weeks."""
    since = max(now - WEEKS * 7 * 86400, min(used, default=now))
    weeks = (now - since) / 7 / 86400
    turns = sum(start >= since for start, _ in runs)
    return turns / weeks if weeks >= 2 and turns else None


def take_turns(
    loads: Sequence[Load],
    habits: Mapping[str, Habit],
    started: Mapping[str, int],
    skipped: Mapping[str, str],
    forecast: Forecast,
    tz: ZoneInfo,
    now: int,
    prices: Prices | None = None,
    done: Collection[str] = (),
    loaded: Collection[str] = (),
) -> Turns:
    """`done` had their turn today, and can have one tomorrow. `loaded` were filled by someone, so
    their turn is the first that comes, whatever the habits say."""
    today = datetime.fromtimestamp(now, tz).date()
    last = {of: datetime.fromtimestamp(ts, tz).date() for of, ts in started.items()}

    def ask(which: Sequence[Load]) -> Days:
        return advise_days(which, started, forecast, tz, now, prices)

    def wait_on(day: date) -> dict[str, Wait]:
        found = _waits(loads, habits, last, skipped, day)
        return {of: wait for of, wait in found.items() if of not in loaded}

    waits = {"today": wait_on(today)}
    waits["today"] |= {of: Wait("done") for of in done}
    busy = {of for of, a in ask(loads).today.items() if a.running}
    for of in busy:
        waits["today"].pop(of, None)
    first = ask([load for load in loads if load.id not in waits["today"]])
    for of, advice in first.today.items():
        # Tomorrow follows from what is likely to happen today.
        if of not in busy and _worth_it(advice):
            last[of] = today
    waits["tomorrow"] = wait_on(today + timedelta(days=1))
    if not waits["today"] and not waits["tomorrow"] and not loaded:
        return Turns(first, waits)
    second = ask([load for load in loads if load.id not in waits["tomorrow"]])
    soon = {}
    for load in loads:
        may = [day for day in ("today", "tomorrow") if load.id not in waits[day]]
        if load.id in loaded and load.id not in busy and _worth_it(first.today[load.id]):
            chosen = first.today[load.id]  # nobody wants wet laundry to wait for a sunnier day
        elif len(may) == 2 or may == ["today"] and load.id in busy:
            chosen = first.soon.get(load.id)
        elif may:
            chosen = (first.today if may == ["today"] else second.tomorrow).get(load.id)
        else:
            chosen = None
        if chosen:
            soon[load.id] = chosen
    return Turns(Days(soon, first.today, second.tomorrow), waits)


def _worth_it(advice) -> bool:
    """Whether people would use this moment, and not wait for the free hours of another day."""
    if advice.best is None:
        return False
    return not advice.load.free or advice.best.paid_kwh <= advice.best.grid_kwh / 2


def _waits(
    loads: Sequence[Load],
    habits: Mapping[str, Habit],
    last: Mapping[str, date],
    skipped: Mapping[str, str],
    day: date,
) -> dict[str, Wait]:
    found: dict[str, Wait] = {}
    taken = set()
    for load in loads:
        habit = habits.get(load.id, Habit())
        if skipped.get(load.id) == day.isoformat():
            found[load.id] = Wait("skipped")
        if not (first := habit.day_after):
            continue
        washed, dried = last.get(first), last.get(load.id)
        is_wet = washed and (dried is None or dried <= washed)
        if is_wet and 0 < (day - washed).days <= DRY_WITHIN:
            if load.id not in found:
                taken.add(first)
        elif load.id not in found:
            if dried == day:
                taken.add(first)
            until = washed + timedelta(days=1) if is_wet and washed == day else None
            found[load.id] = Wait("after_first", until)
    for load in loads:
        habit = habits.get(load.id, Habit())
        if load.id in found:
            continue
        if load.id in taken:
            found[load.id] = Wait("other_first", day + timedelta(days=1))
        elif habit.per_week and load.id in last:
            due = last[load.id] + timedelta(days=max(round(7 / habit.per_week), 1))
            if day < due:
                found[load.id] = Wait("not_yet", due)
        elif last.get(load.id) == day and load.id in {h.day_after for h in habits.values()}:
            found[load.id] = Wait("not_yet", day + timedelta(days=1))
    return found
