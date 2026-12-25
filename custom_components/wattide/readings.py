"""Reads the statistics that Home Assistant already keeps. No token and no copy of them."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import UTC, datetime

from homeassistant.components.energy.data import async_get_manager
from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.statistics import statistics_during_period
from homeassistant.core import HomeAssistant

from .core.forecast import Measured
from .core.meters import (
    FIVE_MINUTES,
    HOUR,
    Total,
    _sensors,
    _used_by,
    balance,
    find_sources,
    make_readings,
)
from .core.schemas import SLOT
from .engine import LEARN_DAYS, LOAD_DAYS

DETAIL = 10 * 86400  # how long Home Assistant keeps totals per five minutes, by default
LEAD = 86400


async def async_preferences(hass: HomeAssistant) -> Mapping:
    return (await async_get_manager(hass)).data or {}


async def async_read(
    hass: HomeAssistant, prefs: Mapping, meters: Mapping[str, str], now: int
) -> tuple[dict[int, Measured], dict[str, dict[int, float]]]:
    sources = find_sources(prefs, complete=True)
    sensors = {kind: _sensors(prefs, meter) for kind, meter in meters.items()}

    def read() -> tuple[dict[int, Measured], dict[str, dict[int, float]]]:
        recent = (now - DETAIL) // HOUR * HOUR
        fine = _statistics(hass, sources.all, recent - LEAD, now, "5minute")
        readings = make_readings(sources, fine, recent, now)
        history = {
            r["ts"]: Measured(r["import_wh"], r["export_wh"], r.get("solar_wh")) for r in readings
        }
        since = (now - LOAD_DAYS * 86400) // HOUR * HOUR
        coarse = _statistics(hass, sources.all, since - LEAD, now, "hour")
        for ts, quarter in _by_hour(sources, coarse, since, recent).items():
            for i in range(4):
                history.setdefault(ts + i * SLOT, quarter)
        loads = {kind: _load(hass, names, now, recent) for kind, names in sensors.items()}
        return dict(sorted(history.items())), loads

    return await get_instance(hass).async_add_executor_job(read)


def read_hours(hass: HomeAssistant, sources, since: int, until: int) -> dict[int, Measured]:
    """The average quarter of every hour, as far back as those are kept."""
    since = -(-since // HOUR) * HOUR
    return _by_hour(
        sources, _statistics(hass, sources.all, since - LEAD, until, "hour"), since, until
    )


def _statistics(hass: HomeAssistant, names, since: int, until: int, period: str) -> dict:
    found = statistics_during_period(
        hass,
        datetime.fromtimestamp(since, UTC),
        datetime.fromtimestamp(until, UTC),
        set(names),
        period,
        {"energy": "Wh", "power": "W"},
        {"sum", "mean"},
    )
    # The calculations expect milliseconds, like the web socket gives.
    return {n: [{**row, "start": row["start"] * 1000} for row in rows] for n, rows in found.items()}


def _by_hour(sources, rows: Mapping, since: int, until: int) -> dict[int, Measured]:
    """A fourth of every hour, for the days that are no longer kept per five minutes."""
    totals = {name: Total(rows.get(name, []), HOUR) for name in sources.all}
    found = {}
    for ts in range(since, until, HOUR):

        def added(names, ts=ts) -> float | None:
            parts = [totals[name].during(ts, ts + HOUR) for name in names]
            return None if not parts or None in parts else sum(parts) / 4

        if hour := balance(sources, added):
            found[ts] = Measured(*hour)
    return found


def _load(hass: HomeAssistant, names: list[str], now: int, recent: int) -> dict[int, float]:
    since = (now - LEARN_DAYS * 86400) // HOUR * HOUR
    hours = _used_by(names, _statistics(hass, names, since - HOUR, now, "hour"), HOUR, since, now)
    rows = _statistics(hass, names, recent - HOUR, now, "5minute")
    fine = _used_by(names, rows, FIVE_MINUTES, recent, now)
    quarters = {}
    for ts in range(recent, now - SLOT + 1, SLOT):
        parts = [fine.get(t) for t in range(ts, ts + SLOT, FIVE_MINUTES)]
        if None not in parts:
            quarters[ts] = round(sum(parts), 3)
    for ts, wh in hours.items():
        whole = range(ts, ts + HOUR, SLOT)
        if not all(t in quarters for t in whole):
            quarters.update(dict.fromkeys(whole, round(wh / 4, 3)))
    return quarters
