"""Learns what a heat pump and an electric boiler use, from the past, per hour.

Plain calculations without a database, network or clock. All series map the start of an hour
(UTC seconds) to the energy (Wh) or the average outdoor temperature (°C) in that hour.

A heat pump follows the weather. A house loses heat in proportion to how much colder it is
outside than a balance temperature, it reacts slowly, and heat costs more power in the cold:

    use = rest(hour) + slope x shape(hour) x max(0, balance - smoothed outside) x cost(outside)

A boiler follows habits: what people use, and the hours in which it may heat. Its expected use
is an average, not a median, because the median of short bursts at changing times is zero.
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Callable, Container, Iterable, Mapping
from dataclasses import dataclass, field
from datetime import date, datetime
from statistics import mean
from zoneinfo import ZoneInfo

HOUR = 3600
DAY_HOURS = 24

# Recent days say more, because habits and settings change. How fast hardly mattered in a
# replay (see docs/planning.md), as long as it is weeks and not months. A heat pump also has to
# remember what cold days were like.
HABIT_HALF_LIFE = 14
HEAT_PUMP_HALF_LIFE = 30
# Less than this and nothing is learned.
MIN_DAYS = 7
MIN_HOURS_PER_DAY = 20

BALANCES = tuple(b / 2 for b in range(24, 41))  # °C
MEMORIES = (3, 12, 24, 48, 72)  # hours after which the house has followed for two thirds
# With little spread in the weather, many combinations fit about as well. Lean to these.
USUAL_BALANCE, USUAL_MEMORY = 16.0, 24
LEAN = 0.002

# An air source heat pump needs about 2.5% more power for the same heat per degree colder.
COST_PER_DEGREE = 0.025
COST_AT = 7.0
# An hour with few examples leans on the whole day, as if it had this many days.
PRIOR_DAYS = 3
# A heat pump can use more than in its busiest hour so far, but not many times more.
MOST = 2


# When the days before were colder than this on average, a heat pump that uses nothing at all for
# longer than two days wasn't measured. In warmer weather it is simply off.
SURELY_HEATING = 14.0
LONG_OFF = 48  # hours


def runs_of_same(series: Mapping[int, float], longest: int) -> list[list[int]]:
    """The times of every run of more than `longest` equal values."""
    runs: list[list[int]] = []
    for ts in sorted(series):
        if not runs or series[ts] != series[runs[-1][0]]:
            runs.append([])
        runs[-1].append(ts)
    return [run for run in runs if len(run) > longest]


def doubtful(used_wh: Mapping[int, float], felt: Mapping[int, float] | None = None) -> set[int]:
    """Hours in a long time without any use, in which the device was off or not measured.

    `felt` is the smoothed outdoor temperature, for a heat pump: when it is warm, no use is just
    what to expect. But a sensor that also read zero through days of cold was broken, and then
    its zeros on warm days say nothing either. For a boiler, no use means nobody was home, which
    says nothing about other days.
    """
    found: set[int] = set()
    for run in runs_of_same(used_wh, LONG_OFF):
        if used_wh[run[0]]:
            continue
        cold = run if felt is None else [ts for ts in run if felt.get(ts, 0.0) < SURELY_HEATING]
        found.update(run if len(cold) > LONG_OFF else cold)
    return found


def cost(temperature: float) -> float:
    """Power for the same heat, compared with 7 °C outside."""
    return min(max(1 - COST_PER_DEGREE * (temperature - COST_AT), 0.6), 1.6)


def smooth(temperature: Mapping[int, float], memory: float) -> dict[int, float]:
    """What a house still feels of the past hours."""
    result: dict[int, float] = {}
    level, before = None, None
    for ts in sorted(temperature):
        now = temperature[ts]
        if level is None or ts - before > 2 * memory * HOUR:
            level = now
        else:
            level += (now - level) * (1 - math.exp(-(ts - before) / HOUR / memory))
        result[ts], before = level, ts
    return result


@dataclass(frozen=True)
class HeatPump:
    balance: float  # °C
    memory: float  # hours
    slope: float  # W per degree below the balance temperature, at 7 °C outside
    rest: Mapping[int, float]  # local hour -> W, whatever the weather
    shape: Mapping[int, float]  # local hour -> factor, on average 1
    days: int
    # No hour is forecast above this (W). After a summer the first cold lies far outside what was
    # learned from, and a line through a few mild days can point anywhere.
    most: float = math.inf

    def expect(
        self, hours: Iterable[int], temperature: Mapping[int, float], tz: ZoneInfo
    ) -> dict[int, float]:
        """W per hour. `temperature` also has the hours before, for the slow house."""
        felt = smooth(temperature, self.memory)
        result = {}
        for ts in hours:
            hour = _hour(ts, tz)
            pull = max(self.balance - felt[ts], 0.0) * cost(temperature[ts])
            watts = self.rest[hour] + self.slope * self.shape[hour] * pull
            result[ts] = min(watts, self.most)
        return result


@dataclass(frozen=True)
class Habit:
    """Use that depends on the time and the kind of day only."""

    watts: Mapping[tuple[bool, int], float]  # (weekend, local hour) -> W
    days: int

    def expect(self, hours: Iterable[int], tz: ZoneInfo) -> dict[int, float]:
        return {ts: self.watts[_weekend(ts, tz), _hour(ts, tz)] for ts in hours}


def learn_habit(
    used_wh: Mapping[int, float],
    tz: ZoneInfo,
    half_life: float = HABIT_HALF_LIFE,
    min_days: int = MIN_DAYS,
) -> Habit | None:
    days = _whole_days(used_wh, tz)
    if len(days) < min_days:
        return None
    weight = _weights(days, half_life)
    # First any day, then that as the starting point for weekdays and weekends.
    every, kind = defaultdict(_Mean), defaultdict(_Mean)
    for day, hours in days.items():
        for ts in hours:
            hour = _hour(ts, tz)
            every[hour].add(used_wh[ts], weight[day])
            kind[_weekend(ts, tz), hour].add(used_wh[ts], weight[day])
    overall = _Mean.of(every.values())
    usual = {h: every[h].value(overall, 0) for h in range(DAY_HOURS)}
    return Habit(
        {
            (weekend, h): kind[weekend, h].value(usual[h], PRIOR_DAYS)
            for weekend in (False, True)
            for h in range(DAY_HOURS)
        },
        len(days),
    )


def learn_heat_pump(
    used_wh: Mapping[int, float],
    temperature: Mapping[int, float],
    tz: ZoneInfo,
    felt: Mapping[int, Mapping[int, float]] | None = None,
    half_life: float = HEAT_PUMP_HALF_LIFE,
) -> HeatPump | None:
    """The balance temperature and memory that explain the days best, then the hours.

    `felt` has the smoothed temperatures per memory, to spare work when learning repeatedly.
    """
    days = _whole_days({ts: wh for ts, wh in used_wh.items() if ts in temperature}, tz)
    if len(days) < MIN_DAYS:
        return None
    weight = _weights(days, half_life)
    felt = felt or {m: smooth(temperature, m) for m in MEMORIES}
    # Average power per day: a heat pump that starts an hour later is not a surprise here.
    used = {day: mean(used_wh[ts] for ts in hours) for day, hours in days.items()}
    spread = _line([(0.0, used[d], weight[d]) for d in days]).error or 1.0

    best = None
    for memory in MEMORIES:
        colds = {d: [(felt[memory][ts], cost(temperature[ts])) for ts in days[d]] for d in days}
        for balance in BALANCES:
            points = [
                (mean(max(balance - t, 0.0) * c for t, c in colds[d]), used[d], weight[d])
                for d in days
            ]
            line = _line(points)
            unusual = ((balance - USUAL_BALANCE) / 2) ** 2 + math.log2(memory / USUAL_MEMORY) ** 2
            score = line.error / spread + LEAN * unusual
            if best is None or score < best[0]:
                best = score, memory, balance, line
    _, memory, balance, line = best
    return _hours(used_wh, temperature, felt[memory], days, weight, tz, balance, memory, line)


def _hours(used_wh, temperature, felt, days, weight, tz, balance, memory, line) -> HeatPump:
    """Divide the use of a day over its hours: a part for the weather and a part that stays."""
    by_hour = defaultdict(list)
    for day, hours in days.items():
        for ts in hours:
            pull = max(balance - felt[ts], 0.0) * cost(temperature[ts])
            by_hour[_hour(ts, tz)].append((pull, used_wh[ts], weight[day]))
    rest, shape = {}, {}
    for h in range(DAY_HOURS):
        # Two unknowns for each hour, pulled towards the line of the whole day.
        rest[h], slope = _pulled_line(by_hour[h], line)
        shape[h] = slope / line.slope if line.slope else 1.0
    most = MOST * max(used_wh[ts] for hours in days.values() for ts in hours)
    return HeatPump(balance, memory, line.slope, rest, shape, len(days), most)


# ---------------------------------------------------------------------- small statistics


@dataclass(frozen=True)
class _Fit:
    rest: float
    slope: float
    error: float  # weighted mean of the squared differences


def _line(points: list[tuple[float, float, float]]) -> _Fit:
    """Weighted least squares for y = rest + slope x, neither below zero."""
    total = sum(w for *_, w in points)
    mx = sum(x * w for x, _, w in points) / total
    my = sum(y * w for _, y, w in points) / total
    sxx = sum(w * (x - mx) ** 2 for x, _, w in points)
    sxy = sum(w * (x - mx) * (y - my) for x, y, w in points)
    slope = max(sxy / sxx, 0.0) if sxx > 1e-9 else 0.0
    rest = my - slope * mx
    if rest < 0:
        rest = 0.0
        slope = sum(w * x * y for x, y, w in points) / sum(w * x * x for x, _, w in points)
    error = sum(w * (y - rest - slope * x) ** 2 for x, y, w in points) / total
    return _Fit(rest, slope, error)


def _pulled_line(points: list[tuple[float, float, float]], to: _Fit) -> tuple[float, float]:
    """Like `_line`, but with `PRIOR_DAYS` imaginary days that follow `to` exactly."""
    if not points:
        return to.rest, to.slope
    typical = mean(x for x, *_ in points) or 1.0
    # The imaginary days lie at zero and at twice the usual cold, so they hold both unknowns.
    imagined = [(x, to.rest + to.slope * x, PRIOR_DAYS / 2) for x in (0.0, 2 * typical)]
    fit = _line([*points, *imagined])
    return fit.rest, fit.slope


@dataclass
class _Mean:
    total: float = 0.0
    weight: float = 0.0

    def add(self, value: float, weight: float) -> None:
        self.total += value * weight
        self.weight += weight

    def value(self, prior: float, prior_weight: float) -> float:
        weight = self.weight + prior_weight
        return (self.total + prior * prior_weight) / weight if weight else prior

    @staticmethod
    def of(parts: Iterable[_Mean]) -> float:
        parts = list(parts)
        return sum(p.total for p in parts) / sum(p.weight for p in parts)


def _whole_days(series: Mapping[int, float], tz: ZoneInfo) -> dict[date, list[int]]:
    days = defaultdict(list)
    for ts in sorted(series):
        days[datetime.fromtimestamp(ts, tz).date()].append(ts)
    return {d: hours for d, hours in days.items() if len(hours) >= MIN_HOURS_PER_DAY}


def _weights(days: Iterable[date], half_life: float) -> dict[date, float]:
    last = max(days)
    return {d: 0.5 ** ((last - d).days / half_life) for d in days}


def _hour(ts: int, tz: ZoneInfo) -> int:
    return datetime.fromtimestamp(ts, tz).hour


def _weekend(ts: int, tz: ZoneInfo) -> bool:
    return datetime.fromtimestamp(ts, tz).weekday() >= 5


# ---------------------------------------------------------------------- how good is it


@dataclass
class Score:
    """How far a forecast was off, over all days that were tried."""

    days: int = 0
    used_kwh: float = 0.0  # per day
    day_error_kwh: float = 0.0  # average miss in the total of a day
    hour_error_w: float = 0.0  # average miss in one hour
    bias_kwh: float = 0.0  # per day; above zero is forecast too high
    _misses: list = field(default_factory=list, repr=False)

    def add(self, expected: Mapping[int, float], real: Mapping[int, float]) -> None:
        self._misses.append(
            (
                sum(real.values()) / 1000,
                sum(expected[ts] - real[ts] for ts in real) / 1000,
                mean(abs(expected[ts] - real[ts]) for ts in real),
            )
        )
        self.days = len(self._misses)
        self.used_kwh = mean(u for u, _, _ in self._misses)
        self.bias_kwh = mean(m for _, m, _ in self._misses)
        self.day_error_kwh = mean(abs(m) for _, m, _ in self._misses)
        self.hour_error_w = mean(h for *_, h in self._misses)


Method = Callable[[dict[int, float], list[int]], Mapping[int, float] | None]


def replay(
    used_wh: Mapping[int, float],
    methods: Mapping[str, Method],
    tz: ZoneInfo,
    learn_days: int,
    months: Container[int] = range(1, 13),
) -> dict[str, Score]:
    """Forecast every past day with only what was known at its start, and compare.

    Only days that every method could forecast count, so the scores can be compared. And only
    those in `months`, though all others are learned from.
    """
    scores = {name: Score() for name in methods}
    for day, hours in _whole_days(used_wh, tz).items():
        if day.month not in months:
            continue
        begin = hours[0]
        known = {ts: wh for ts, wh in used_wh.items() if begin - learn_days * 86400 <= ts < begin}
        made = {name: method(known, hours) for name, method in methods.items()}
        if any(m is None for m in made.values()):
            continue
        real = {ts: used_wh[ts] for ts in hours}
        for name, expected in made.items():
            scores[name].add(expected, real)
    return scores
