"""The page of Wattide in the menu of Home Assistant, and what it shows.

The page is one file, `panel/wattide-panel.js`, that loads nothing from elsewhere.
"""

from __future__ import annotations

import time
from datetime import datetime, timedelta
from pathlib import Path

import voluptuous as vol
from homeassistant.components import frontend, panel_custom, websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback
from homeassistant.loader import async_get_integration
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .coordinator import Result, WattideCoordinator, advice_of
from .core.forecast import SLOT_HOURS
from .core.measurements import midnight, use_w
from .core.planner import Advice, Load
from .core.schemas import SLOT
from .delay import find_delay

FILES = "/wattide_files"
# What the chart shows of the past.
LEAD = 3 * 3600
# The quarter that is going on has no reading yet. A longer gap stays a gap.
LATE = 3600


async def async_setup_page(hass: HomeAssistant) -> None:
    """What stays the same as long as Home Assistant runs."""
    websocket_api.async_register_command(hass, ws_page)
    websocket_api.async_register_command(hass, ws_started)
    websocket_api.async_register_command(hass, ws_skip)
    websocket_api.async_register_command(hass, ws_boiler)
    folder = str(Path(__file__).parent / "panel")
    await hass.http.async_register_static_paths([StaticPathConfig(FILES, folder, True)])


async def async_show_page(hass: HomeAssistant) -> None:
    if DOMAIN in hass.data.get(frontend.DATA_PANELS, {}):
        return  # it stays while the integration loads again
    version = (await async_get_integration(hass, DOMAIN)).version
    await panel_custom.async_register_panel(
        hass,
        DOMAIN,
        "wattide-panel",
        sidebar_title="Wattide",
        sidebar_icon="mdi:solar-power-variant",
        # Browsers keep the file, so a new version needs a new address.
        module_url=f"{FILES}/wattide-panel.js?v={version}",
    )


@callback
def async_hide_page(hass: HomeAssistant) -> None:
    frontend.async_remove_panel(hass, DOMAIN, warn_if_unknown=False)


def _coordinator(hass: HomeAssistant) -> WattideCoordinator | None:
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    return entries[0].runtime_data if entries else None


@websocket_api.websocket_command({vol.Required("type"): "wattide/page"})
@callback
def ws_page(hass: HomeAssistant, connection, msg: dict) -> None:
    if (coordinator := _coordinator(hass)) is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Wattide is not loaded")
        return
    connection.send_result(msg["id"], page(coordinator, int(time.time())))


@websocket_api.websocket_command(
    {
        vol.Required("type"): "wattide/started",
        vol.Required("appliance"): str,
        vol.Required("started"): bool,
    }
)
@websocket_api.async_response
async def ws_started(hass: HomeAssistant, connection, msg: dict) -> None:
    coordinator = _coordinator(hass)
    if coordinator is None or msg["appliance"] not in {load.id for load in coordinator.loads}:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown appliance")
        return
    if msg["started"]:
        await coordinator.async_started(msg["appliance"])
    else:
        await coordinator.async_not_started(msg["appliance"])
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "wattide/skip",
        vol.Required("appliance"): str,
        vol.Required("skip"): bool,
    }
)
@websocket_api.async_response
async def ws_skip(hass: HomeAssistant, connection, msg: dict) -> None:
    coordinator = _coordinator(hass)
    if coordinator is None or msg["appliance"] not in {load.id for load in coordinator.loads}:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown appliance")
        return
    await coordinator.async_skip(msg["appliance"], msg["skip"])
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {vol.Required("type"): "wattide/boiler", vol.Required("automatic"): bool}
)
@websocket_api.async_response
async def ws_boiler(hass: HomeAssistant, connection, msg: dict) -> None:
    coordinator = _coordinator(hass)
    if coordinator is None or not coordinator.plug:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "No plug was chosen")
        return
    await coordinator.async_pause(not msg["automatic"])
    connection.send_result(msg["id"])


def page(coordinator: WattideCoordinator, now: int) -> dict:
    result = coordinator.data
    tz = dt_util.get_default_time_zone()
    today = datetime.fromtimestamp(now, tz).date()
    start, split, end = (midnight(today + timedelta(days=i), tz) for i in range(3))
    points = _points(result, min(start, now - LEAD), end)
    if not coordinator.panels:
        points = [point | {"solar": None} for point in points]
    if result.prices:
        for point in points:
            if point["ts"] in result.prices:
                point["price"] = round(result.prices[point["ts"]][0], 4)
    return {
        "now": now,
        "made": result.made,
        "source": result.forecast.source,
        "panels": bool(coordinator.panels),
        "use_learned": result.forecast.use_learned,
        "from": now - LEAD,
        "midnight": split,
        "end": end,
        "points": [p for p in points if p["ts"] >= now - LEAD - SLOT],
        "days": [_day(points, start, split), _day(points, split, end)],
        "appliances": [
            _appliance(
                load,
                result,
                load.id in coordinator.own_meters,
                coordinator.habits[load.id].day_after,
            )
            | _machine(coordinator, load.id)
            | {"delay": _delays(coordinator, load.id, now)}
            for load in coordinator.loads
        ]
        # Nobody has to turn it on, and its meter tells the rest.
        + [
            _appliance(load, result, True, None) | {"plug": _plug(coordinator, now)}
            for load in (result.boiler,)
            if load
        ],
        "quality": {
            of: {"days": q.days, "error": q.error_kwh, "measured": q.measured_kwh, "good": q.good}
            for of, q in result.quality.items()
        },
        # Prices after this are an estimate. Null when there is nothing to look up.
        "prices_until": result.prices_until,
        "no_prices": result.no_prices,
        "week": result.week,
        "always_on": result.always_on_w and round(result.always_on_w),
        "last_reading": max(result.measured, default=None),
    }


def _points(result: Result, since: int, end: int) -> list[dict]:
    """W per quarter: what was measured, and from there on what is expected."""
    found = result.forecast
    points = []
    for ts, m in result.measured.items():
        if ts < since:
            continue
        solar = None if m.solar_wh is None else round(m.solar_wh / SLOT_HOURS)
        use = use_w(m)
        points.append(
            {
                "ts": ts,
                "measured": True,
                "solar": solar,
                "use": None if use is None else round(use),
                "parts": {
                    kind: round(series[ts] / SLOT_HOURS)
                    for kind, series in result.used.items()
                    if ts in series
                },
            }
        )

    def expected(ts: int, of: int) -> dict:
        return {
            "ts": ts,
            "measured": False,
            "solar": None if found.source == "none" else round(found.solar[of]),
            "use": round(found.use[of]),
            "parts": {kind: round(series[of]) for kind, series in found.parts.items()},
        }

    first = found.slots[0]
    last = points[-1]["ts"] if points else first
    if first - last <= LATE:
        points += [expected(ts, first) for ts in range(last + SLOT, first, SLOT)]
    return points + [expected(ts, ts) for ts in found.slots if ts < end]


def _day(points: list[dict], start: int, end: int) -> dict:
    """The totals of a day (kWh), and which part of them was measured already."""

    def total(values) -> float:
        return round(sum(values) * SLOT_HOURS / 1000, 3)

    here = [p for p in points if start <= p["ts"] < end]
    past = [p for p in here if p["measured"]]
    return {
        "solar": total(p["solar"] or 0 for p in here),
        "use": total(p["use"] or 0 for p in here),
        "direct": total(min(p["solar"] or 0, p["use"] or 0) for p in here),
        "solar_measured": total(p["solar"] or 0 for p in past),
        "use_measured": total(p["use"] or 0 for p in past),
        "parts": {
            kind: total(p["parts"].get(kind, 0) for p in here)
            for kind in dict.fromkeys(k for p in here for k in p["parts"])
        },
        # A day of which a part is unknown has no total worth showing.
        "complete": len(here) * SLOT >= (end - start) * 0.95,
    }


def _appliance(load: Load, result: Result, metered: bool, follows: str | None) -> dict:
    money = not result.battery
    return {
        "id": load.id,
        "name": load.name,
        "kind": load.kind,
        "after": load.after,
        "free": [t.isoformat("minutes") for t in load.free] if load.free else None,
        "today": _advice(result.advice.today.get(load.id), money),
        "tomorrow": _advice(result.advice.tomorrow.get(load.id), money),
        "waits": {
            day: {"reason": wait.reason, "until": wait.until and wait.until.isoformat()}
            for day, waits in result.waits.items()
            if (wait := waits.get(load.id))
        },
        # W per quarter of its programme.
        "power": [round(w) for w in load.profile_w],
        "last": result.started.get(load.id),
        "per_week": result.per_week.get(load.id),
        "metered": metered,
        # The appliance that has its turn on an earlier day.
        "follows": follows,
    }


def _machine(coordinator: WattideCoordinator, of: str) -> dict:
    """Whether Wattide starts it, and whether someone filled it for that."""
    if of not in coordinator.starters:
        return {}
    return {"machine": {"loaded": of in coordinator.loaded}}


def _delays(coordinator: WattideCoordinator, of: str, now: int) -> dict:
    """How long to set the delay for each day, when that is done right now."""
    tz = dt_util.get_default_time_zone()
    found = {
        day: find_delay(advice_of(coordinator.data, day, of), coordinator.delays[of], now, tz)
        for day in ("today", "tomorrow")
    }
    return {
        day: {"wait": delay.wait, "from": delay.possible_from}
        for day, delay in found.items()
        if delay
    }


def _plug(coordinator: WattideCoordinator, now: int) -> dict | None:
    if not coordinator.plug:
        return None
    turn = coordinator.turn
    return {
        "hours": coordinator.boiler_on_for / 3600,
        "paused": coordinator.paused,
        "by_hand": now < turn.by_hand_until,
        # It can last longer, when the water isn't hot yet.
        "until": max(turn.end, now) if turn.active(now) and not coordinator.paused else None,
    }


def _advice(advice: Advice | None, money: bool) -> dict | None:
    if advice is None:
        return None
    if advice.running:
        return {"reason": advice.reason, "start": advice.running[0], "end": advice.running[1]}
    best = advice.best
    euros = {}
    if money and advice.saves is not None:
        euros = {"cost": round(best.cost, 3), "saves": round(advice.saves, 3)}
    return {"reason": advice.reason, "follows_run": advice.follows_run} | (
        euros
        | {
            "start": best.start,
            "end": best.end,
            "latest": advice.latest_start,
            "share": round(best.solar_share, 3),
            "grid": round(best.grid_kwh, 3),
            "paid": round(best.paid_kwh, 3),
        }
        if best
        else {}
    )
