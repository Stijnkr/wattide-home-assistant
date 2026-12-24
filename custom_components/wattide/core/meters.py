"""Turns the statistics of Home Assistant into energy per quarter of an hour.

Plain calculations without a network, so they work inside Home Assistant as well as outside it.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field

from .demand import runs_of_same
from .schemas import SLOT

FIVE_MINUTES = 300
HOUR = 3600
# An inverter that counts in steps of this many Wh or more says little about one quarter.
COARSE_WH = 20
# The energy of one step is spread over at most this long before it.
LONGEST_STEP = 2 * 3600
OFFLINE = 1800
# Nobody measured a device while its counter was silent for longer than this.
SILENT = 2 * HOUR
# A sensor that shows the same value for longer than this is broken.
STUCK = 48 * 3600
MOST_WATTS = 30_000


class BridgeError(Exception):
    """Something that may be over in a minute."""

    def __init__(self, message: str, code: str = "home_assistant_unreachable") -> None:
        super().__init__(message)
        self.code = code  # for the web app


class BridgeRefused(BridgeError):
    """Something a person has to change first."""


@dataclass(frozen=True)
class Sources:
    grid_import: tuple[str, ...]
    grid_export: tuple[str, ...]
    solar: tuple[str, ...]
    # The power (W) that belongs to a solar meter, for those that have one.
    solar_power: Mapping[str, str] = field(default_factory=dict)
    battery_out: tuple[str, ...] = ()
    battery_in: tuple[str, ...] = ()
    # Whether these are all meters of the home, so that no solar meter means no panels.
    complete: bool = False

    @property
    def all(self) -> list[str]:
        meters = [*self.grid_import, *self.grid_export, *self.solar]
        meters += [*self.battery_out, *self.battery_in]
        return list(dict.fromkeys([*meters, *self.solar_power.values()]))


def find_sources(prefs: Mapping, complete: bool = False) -> Sources:
    """The meters chosen in the energy dashboard of Home Assistant.

    Taken as `complete`, a home may have a battery, and do without a meter for what it returns
    when it has no solar panels."""
    imports, exports, solar, power = [], [], [], {}
    battery_out, battery_in = [], []
    for source in prefs.get("energy_sources", []):
        if source["type"] == "solar":
            solar.append(source["stat_energy_from"])
            if source.get("stat_rate"):
                power[source["stat_energy_from"]] = source["stat_rate"]
        elif source["type"] == "grid":
            # Older versions have a list for each direction.
            imports += [f["stat_energy_from"] for f in source.get("flow_from", [])]
            exports += [f["stat_energy_to"] for f in source.get("flow_to", [])]
            imports.append(source.get("stat_energy_from"))
            exports.append(source.get("stat_energy_to"))
        elif source["type"] == "battery" and complete:
            battery_out.append(source.get("stat_energy_from"))
            battery_in.append(source.get("stat_energy_to"))
        elif source["type"] == "battery":
            raise BridgeRefused(
                "The energy dashboard has a battery. Wattide can't tell its power from "
                "the use of the house yet.",
                "home_assistant_battery",
            )
    found = Sources(
        *(tuple(dict.fromkeys(filter(None, s))) for s in (imports, exports, solar)),
        power,
        *(tuple(dict.fromkeys(filter(None, s))) for s in (battery_out, battery_in)),
        complete,
    )
    can_return = found.solar or found.battery_out
    if not found.grid_import or (not found.grid_export and (can_return or not complete)):
        raise BridgeRefused(
            "The energy dashboard of Home Assistant needs a meter for both consumption from "
            "the grid and return to the grid.",
            "home_assistant_dashboard",
        )
    return found


def balance(sources: Sources, added: Callable) -> tuple[float, float, float | None] | None:
    """What came from the grid, went back and came from the sun, or None when that is unknown.

    `added` gives the energy that meters counted together. What a battery gives counts as
    bought and what it takes as returned, because then the rest is what the home used."""
    bought = added(sources.grid_import)
    returned = added(sources.grid_export) if sources.grid_export else 0.0
    if bought is None or returned is None:
        return None
    solar = added(sources.solar)
    if sources.complete and not sources.solar and returned == 0:
        solar = 0.0
    given = added(sources.battery_out) if sources.battery_out else 0.0
    taken = added(sources.battery_in) if sources.battery_in else 0.0
    if given is None or taken is None:
        return None
    return bought + given, returned + taken, solar


class Total:
    """A running total (Wh) that can be looked up at any time it is known for certain."""

    def __init__(self, rows: Iterable[Mapping], length: int = FIVE_MINUTES) -> None:
        # A row covers five minutes (or an hour) and holds the total at the end of them.
        self._set(
            {round(r["start"] / 1000) + length: r["sum"] for r in rows if r.get("sum") is not None}
        )

    @classmethod
    def of(cls, known: Mapping[int, float]) -> Total:
        made = cls([])
        made._set(known)
        return made

    def _set(self, known: Mapping[int, float]) -> None:
        self.times = sorted(known)
        self.values = [known[t] for t in self.times]

    def at(self, ts: int) -> float | None:
        i = bisect_left(self.times, ts)
        if i == len(self.times):
            return None
        if self.times[i] == ts:
            return self.values[i]
        # Many inverters go offline at night. When the total is the same afterwards,
        # nothing happened in between.
        if i and self.values[i - 1] == self.values[i]:
            return self.values[i]
        return None

    def during(self, start: int, end: int) -> float | None:
        before, after = self.at(start), self.at(end)
        if before is None or after is None or after < before:
            return None
        return after - before


def spread_steps(total: Total, power: Mapping[int, float] | None = None) -> Total:
    """Fill in what a coarse counter leaves out between two steps.

    Many inverters count per 0.1 kWh. At 125 W that is 0 for three quarters of an hour and then
    a jump, while the energy came in evenly. The counter stays leading, so the sum over a day
    is right to within one step. `power` is the average (W) in the five minutes before each
    time; without it, or when it doesn't fit the counter, the line between steps is straight.
    """
    rises = sorted(b - a for a, b in zip(total.values, total.values[1:], strict=False) if b > a)
    # Not the smallest one: now and then a rise can be cut in two.
    if not rises or (step := rises[len(rises) // 20]) < COARSE_WH:
        return total
    energy = {
        t: max(power[t], 0) * FIVE_MINUTES / 3600 for t in total.times if power and t in power
    }
    complete = len(energy) > 0.95 * len(total.times)
    if complete and abs(sum(energy.values()) - sum(rises)) <= max(2 * step, sum(rises) / 2):
        return _follow_power(total, energy, step)
    return _straight_lines(total)


def _follow_power(total: Total, energy: Mapping[int, float], step: float) -> Total:
    known = {}
    now = total.values[0]
    for ts, counted in zip(total.times, total.values, strict=True):
        # The counter shows the last whole step, so the real total is less than one above it.
        now = min(max(now + energy.get(ts, 0), counted), counted + step)
        known[ts] = now
    return Total.of(known)


def _straight_lines(total: Total) -> Total:
    times, values = total.times, total.values
    known: dict[int, float] = {}
    start = times[0]  # the last step, or when the counter came back
    flat = [start]  # since then, without a rise
    for before, ts, old, new in zip(times, times[1:], values, values[1:], strict=False):
        offline = ts - before > (OFFLINE if new == old else FIVE_MINUTES)
        if offline or new < old:
            known.update(dict.fromkeys(flat, old))
            start, flat = ts, [ts]
        elif new == old:
            flat += range(before + FIVE_MINUTES, ts + 1, FIVE_MINUTES)
        else:
            begin = max(start, ts - LONGEST_STEP)
            for t in flat:
                known[t] = old + (new - old) * max(t - begin, 0) / (ts - begin)
            start, flat = ts, [ts]
    # The next step can still change the last part, so that is unknown for now.
    known.update((t, values[-1]) for t in flat if t == start or t <= times[-1] - LONGEST_STEP)
    return Total.of(known)


def make_readings(sources: Sources, statistics: Mapping, since: int, until: int) -> list[dict]:
    """Readings for every whole quarter in which the grid meter was measured."""
    totals = {name: Total(statistics.get(name, [])) for name in sources.all}
    for name in sources.solar:
        power = {
            round(row["start"] / 1000) + FIVE_MINUTES: row["mean"]
            for row in statistics.get(sources.solar_power.get(name, ""), [])
            if row.get("mean") is not None
        }
        totals[name] = spread_steps(totals[name], power)

    def added(names: tuple[str, ...], ts: int) -> float | None:
        parts = [totals[name].during(ts, ts + SLOT) for name in names]
        if not parts or None in parts:
            return None
        return round(sum(parts), 3)

    readings = []
    for ts in range(-(-since // SLOT) * SLOT, until - SLOT + 1, SLOT):
        found = balance(sources, lambda names, ts=ts: added(names, ts))
        if found is None:
            continue
        bought, returned, solar = found
        reading = {"ts": ts, "import_wh": bought, "export_wh": returned}
        if solar is not None:
            reading["solar_wh"] = solar
        readings.append(reading)
    return readings


def list_devices(prefs: Mapping) -> dict[str, str]:
    """The devices in the energy dashboard: meter -> name."""
    return {
        d["stat_consumption"]: d.get("name") or d["stat_consumption"]
        for d in prefs.get("device_consumption", [])
    }


def _sensors(prefs: Mapping, meter: str) -> list[str]:
    """What tells the use of a device, the best last. Its power often goes back further than
    its counter, and doesn't jump."""
    rates = [
        d["stat_rate"]
        for d in prefs.get("device_consumption", [])
        if d["stat_consumption"] == meter and d.get("stat_rate")
    ]
    return [meter, *rates]


def silences(total: Total, since: int) -> list[tuple[int, int]]:
    """The times in which the counter of a device said nothing.

    An inverter is silent at night, and the same total afterwards tells that nothing happened. A
    device can lose its plug or link for weeks, and then the same total only tells that nobody
    counted. The moments in between at which it showed that same total don't change that.
    """
    found: list[tuple[int, int]] = []
    times = [min(since, *total.times), *total.times] if total.times else []
    values = [*total.values[:1], *total.values]
    for before, after, value in zip(times, times[1:], values, strict=False):
        if after - before <= SILENT:
            continue
        if found and total.at(found[-1][1]) == value:
            found[-1] = found[-1][0], after
        else:
            found.append((before, after))
    return found


def used(rows: Iterable[Mapping], length: int, since: int, until: int) -> dict[int, float]:
    """Energy (Wh) per `length` seconds of one device, from a power sensor or a counter."""
    rows = list(rows)
    power = {round(r["start"] / 1000): r["mean"] for r in rows if r.get("mean") is not None}
    if power:
        found = {ts: max(watts, 0.0) * length / HOUR for ts, watts in power.items()}
    else:
        total = Total(rows, length)
        steps = {ts: total.during(ts, ts + length) for ts in range(since, until, length)}
        silent = silences(total, since)
        starts = [start for start, _ in silent]

        def heard(ts: int) -> bool:
            i = bisect_right(starts, ts + length - 1)
            return not i or silent[i - 1][1] <= ts

        found = {ts: wh for ts, wh in steps.items() if wh is not None and heard(ts)}
    most = MOST_WATTS * length / HOUR
    return {ts: wh for ts, wh in found.items() if since <= ts < until and wh <= most}


def _used_by(sensors: Iterable[str], rows: Mapping, length: int, since: int, until: int):
    result: dict[int, float] = {}
    for name in sensors:
        result |= trusted(used(rows.get(name, []), length, since, until), length)
    return result


def trusted(series: Mapping[int, float], length: int) -> dict[int, float]:
    """Leave out the time in which a sensor was stuck.

    When the link with a device breaks, Home Assistant can go on repeating the last value for
    months. No device that runs uses exactly the same for days on end. Zero is different: that
    can be a device that is off, so `demand.py` judges it.
    """
    stuck = {ts for run in runs_of_same(series, STUCK // length) if series[run[0]] for ts in run}
    return {ts: wh for ts, wh in series.items() if ts not in stuck}
