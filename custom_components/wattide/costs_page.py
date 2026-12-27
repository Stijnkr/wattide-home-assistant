"""Gives the page the comparison of contracts and the advice on a battery, once a day."""

from __future__ import annotations

import asyncio
import time
from dataclasses import replace
from datetime import datetime, timedelta
from functools import partial

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.components.recorder import get_instance
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .coordinator import WattideCoordinator
from .core.measurements import midnight
from .core.meters import BridgeError, find_sources
from .core.planner import SLOT_KWH
from .costs import compare
from .prices import Market
from .readings import async_preferences, read_hours

DAYS = 365
# After the exchange didn't answer.
RETRY_AFTER = 900
COSTS = f"{DOMAIN}_costs"


class Costs:
    """Remembers the last comparison. Prices of the past never change, so those are kept on disk."""

    def __init__(self, hass: HomeAssistant, coordinator: WattideCoordinator) -> None:
        self._hass = hass
        self.coordinator = coordinator
        self._store: Store[dict[str, float]] = Store(hass, 1, f"{DOMAIN}.past_prices")
        self._lock = asyncio.Lock()
        self._market_lock = asyncio.Lock()
        self._basis: object = None
        self._retry_at = 0.0
        self._found: dict = {}

    async def async_get(self) -> dict:
        tz = dt_util.get_default_time_zone()
        today = dt_util.now().date()
        async with self._lock:
            if self._basis == today and time.time() < self._retry_at:
                return self._found
            self._found = await self._async_calculate(tz, today)
            self._basis = today
            failed = self._found.get("problem") == "no_prices"
            self._retry_at = time.time() + RETRY_AFTER if failed else float("inf")
            return self._found

    async def _async_calculate(self, tz, today) -> dict:
        since, until = midnight(today - timedelta(days=DAYS), tz), midnight(today, tz)
        prefs = await async_preferences(self._hass)
        try:
            sources = find_sources(prefs, complete=True)
        except BridgeError:
            return {"problem": "no_readings"}
        # Only what the supplier counts. What a battery did is in there already.
        grid = replace(sources, battery_out=(), battery_in=())
        used = await get_instance(self._hass).async_add_executor_job(
            read_hours, self._hass, grid, since, until
        )
        if not used:
            return {"problem": "no_readings"}
        first = datetime.fromtimestamp(min(used), tz).date()
        market = await self.async_market(first, today, tz)
        if not market:
            return {"problem": "no_prices"}
        found = await self._hass.async_add_executor_job(
            partial(
                compare,
                used,
                market,
                self.coordinator.config_entry.data,
                tz,
                has_battery=bool(sources.battery_out),
            )
        )
        if found is None:
            missing = sum(ts not in market for ts in used) > len(used) / 2
            return {"problem": "no_prices" if missing else "few_days"}
        # Free turns are in the readings at the full price, and nobody can tell which those were.
        free = [
            {"name": load.name, "kwh": round(sum(load.profile_w) * SLOT_KWH, 2)}
            for load in self.coordinator.loads
            if load.free
        ]
        return found | {"free": free, "price": self.coordinator.config_entry.data.get("price")}

    async def async_market(self, first, today, tz) -> dict[int, float]:
        """The price of the exchange per hour, from the day `first` until `today`."""
        since = midnight(today - timedelta(days=DAYS), tz)
        async with self._market_lock:
            kept = await self._store.async_load() or {}
            known = {int(ts): price for ts, price in kept.items() if int(ts) >= since}
            market = await self._hass.async_add_executor_job(_prices, known, first, today, tz)
            if len(market) > len(known):
                await self._store.async_save({str(ts): p for ts, p in market.items()})
            return market


def _prices(known: dict[int, float], first, today, tz) -> dict[int, float]:
    """The average price per hour of the past days, asking only for days that are not known."""
    days = [first + timedelta(days=i) for i in range((today - first).days)]
    missing = [day for day in days if midnight(day, tz) not in known]
    if not missing:
        return known
    market = Market()
    try:
        return known | market.past(missing[0], missing[-1], tz)
    finally:
        market.close()


def costs_of(hass: HomeAssistant, coordinator: WattideCoordinator) -> Costs:
    costs = hass.data.get(COSTS)
    if costs is None or costs.coordinator is not coordinator:  # it was loaded again
        costs = hass.data[COSTS] = Costs(hass, coordinator)
    return costs


def _entry(hass: HomeAssistant):
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    return entries[0] if entries else None


@callback
def async_setup_costs(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, ws_costs)
    websocket_api.async_register_command(hass, ws_contract)


@websocket_api.websocket_command({vol.Required("type"): "wattide/costs"})
@websocket_api.async_response
async def ws_costs(hass: HomeAssistant, connection, msg: dict) -> None:
    if (entry := _entry(hass)) is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Wattide is not loaded")
        return
    connection.send_result(msg["id"], await costs_of(hass, entry.runtime_data).async_get())


@websocket_api.websocket_command(
    {
        vol.Required("type"): "wattide/contract",
        vol.Required("price"): vol.All(vol.Coerce(float), vol.Range(min=0, max=2)),
        vol.Optional("feed_in"): vol.All(vol.Coerce(float), vol.Range(min=-1, max=2)),
    }
)
@websocket_api.require_admin
@callback
def ws_contract(hass: HomeAssistant, connection, msg: dict) -> None:
    """Fills in the price of a contract with one price. The others are asked in the settings."""
    entry = _entry(hass)
    if entry is None or entry.data.get("contract", "fixed") != "fixed":
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "No contract with one price")
        return
    given = {key: msg[key] for key in ("price", "feed_in") if key in msg}
    # This loads the integration again, so that all advice uses the price.
    hass.config_entries.async_update_entry(entry, data={**entry.data, "contract": "fixed", **given})
    connection.send_result(msg["id"])
