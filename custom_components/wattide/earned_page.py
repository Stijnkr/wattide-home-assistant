"""Gives the page what Wattide and the sun saved, once a day."""

from __future__ import annotations

import asyncio
import time
from datetime import datetime, timedelta
from functools import partial

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.components.recorder import get_instance
from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

from .boiler import BOILER, HEATING_W
from .const import DOMAIN
from .coordinator import WattideCoordinator
from .core.forecast import SLOT_HOURS
from .core.measurements import midnight
from .core.meters import HOUR, BridgeError, find_sources
from .core.planner import Load
from .core.schemas import SLOT
from .costs_page import DAYS, RETRY_AFTER, costs_of
from .earned import Ran, earned, turns_of
from .prices import make_prices
from .readings import async_preferences, async_read, read_hours
from .rhythm import PAUSE, STANDBY

EARNED = f"{DOMAIN}_earned"
# Home Assistant adds up the last hour of a day some minutes after it.
LATE = 2 * HOUR


class Earned:
    """Remembers the last result, because a day that is over doesn't change."""

    def __init__(self, hass: HomeAssistant, coordinator: WattideCoordinator) -> None:
        self._hass = hass
        self.coordinator = coordinator
        self._lock = asyncio.Lock()
        self._basis: object = None
        self._retry_at = 0.0
        self._found: dict = {}

    async def async_get(self) -> dict:
        tz = dt_util.get_default_time_zone()
        now = int(time.time())
        today = datetime.fromtimestamp(now - LATE, tz).date()
        async with self._lock:
            if self._basis != today or now >= self._retry_at:
                self._found = await self._async_calculate(tz, today, now)
                self._basis = today
                failed = "problem" in self._found
                self._retry_at = now + RETRY_AFTER if failed else float("inf")
            return self._found

    async def _async_calculate(self, tz, today, now: int) -> dict:
        coordinator = self.coordinator
        contract = coordinator.config_entry.data
        meters = dict(coordinator.own_meters)
        # Without its plug nobody moves the boiler.
        if coordinator.plug and contract.get(BOILER):
            meters[BOILER] = contract[BOILER]
        prefs = await async_preferences(self._hass)
        try:
            sources = find_sources(prefs, complete=True)
            if sources.battery_out:
                # It moves the sun to the evening, so these amounts would be too high.
                return {"problem": "battery"}
            history, used = await async_read(self._hass, prefs, meters, now)
        except BridgeError:
            return {"problem": "no_readings"}
        first, until = midnight(today - timedelta(days=DAYS), tz), midnight(today, tz)
        hours = await get_instance(self._hass).async_add_executor_job(
            read_hours, self._hass, sources, first, until
        )
        for ts, quarter in hours.items():
            for i in range(4):
                history.setdefault(ts + i * SLOT, quarter)
        if not history:
            return {"problem": "no_readings"}
        market = {}
        if contract.get("contract") == "dynamic":
            begin = datetime.fromtimestamp(min(history), tz).date()
            costs = costs_of(self._hass, coordinator)
            hourly = await costs.async_market(max(begin, today - timedelta(days=DAYS)), today, tz)
            if not hourly:
                return {"problem": "no_prices"}
            market = {ts + i * SLOT: price for ts, price in hourly.items() for i in range(4)}
        return await self._hass.async_add_executor_job(
            partial(self._calculate, history, used, market, tz, today)
        )

    def _calculate(self, history, used, market, tz, today) -> dict:
        coordinator = self.coordinator
        entry = coordinator.config_entry
        # What a price was is known, so nothing has to be estimated.
        slots = [ts for ts in sorted(market or history)]
        prices = make_prices(entry.data, slots, market, tz)
        turns, estimated = [], []
        for load in coordinator.loads:
            if series := used.get(load.id):
                usual = sum(load.profile_w)
                runs = turns_of(series, STANDBY, PAUSE)
                turns.append((load, [ran for ran in runs if sum(ran.power) >= 0.2 * usual]))
            elif starts := coordinator.turns_of(load.id):
                # A turn starts somewhere in a quarter, and readings are per quarter.
                turns.append((load, [Ran(ts // SLOT * SLOT, load.profile_w) for ts in starts]))
                estimated.append(load.name)
        if series := used.get(BOILER):
            boiler = Load(BOILER, BOILER, (), kind=BOILER)
            runs = turns_of(series, HEATING_W * SLOT_HOURS)
            turns.append((boiler, [ran for ran in runs if ran.start >= coordinator.plug_since]))
        since = int(entry.created_at.timestamp())
        found = earned(turns, history, prices, tz, since, today, bool(coordinator.panels))
        shown = {one["name"] for one in found["appliances"]}
        return found | {"estimated": [name for name in estimated if name in shown]}


@callback
def async_setup_earned(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, ws_earned)


@websocket_api.websocket_command({vol.Required("type"): "wattide/earned"})
@websocket_api.async_response
async def ws_earned(hass: HomeAssistant, connection, msg: dict) -> None:
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Wattide is not loaded")
        return
    coordinator = entries[0].runtime_data
    found = hass.data.get(EARNED)
    if found is None or found.coordinator is not coordinator:  # it was loaded again
        found = hass.data[EARNED] = Earned(hass, coordinator)
    connection.send_result(msg["id"], await found.async_get())
