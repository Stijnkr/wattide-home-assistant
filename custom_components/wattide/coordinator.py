"""Makes a new forecast and advice every quarter of an hour, and remembers what it needs."""

from __future__ import annotations

import logging
import time
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from datetime import time as clock
from functools import partial
from zoneinfo import ZoneInfo

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import APPLIANCE, DEVICES, DOMAIN, PANELS, PAST_WEATHER_URL, WEATHER_URL
from .core.forecast import Measured
from .core.measurements import midnight
from .core.meters import BridgeError
from .core.planner import Advice, Load, Prices, programme
from .core.schemas import SLOT, PanelArray
from .core.weather import WeatherService, WeatherUnavailable
from .engine import Days, Forecast, Learned, advise_days, learn, make_forecast
from .prices import Market, make_prices
from .quality import Quality, day_ahead, judge
from .readings import async_preferences, async_read

log = logging.getLogger(__name__)

KEEP_DAYS = 35
# How long before the start it is time: enough to walk to the machine.
AHEAD = 10 * 60
# On other days the time hardly matters, and Wattide says so instead.
TIMELY = {"more_solar", "free_hours", "start_now", "before_next", "cheaper"}
# Meters report every few minutes. After this long without readings something is broken.
SILENT = 3 * 3600


@dataclass(frozen=True)
class Result:
    made: int
    forecast: Forecast
    advice: Days
    quality: dict[str, Quality]
    # Of today and yesterday: energy (Wh) per quarter of the home, and of each device.
    measured: dict[int, Measured]
    used: dict[str, dict[int, float]]
    # What a kWh costs and brings per quarter, when the contract is known.
    prices: Prices | None = None
    # Until when those are certain. After that they are estimated from the past week.
    prices_until: int | None = None
    # A battery moves the sun of noon to the evening, so amounts per programme would be too high.
    battery: bool = False


class WattideCoordinator(DataUpdateCoordinator[Result]):
    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, log, name=DOMAIN, config_entry=entry)
        self.weather: WeatherService | None = None
        self.market: Market | None = None
        self._learned: dict[str, tuple[object, Learned | None]] = {}
        self._store: Store[dict] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        self._kept: dict = {}
        self.loads = _appliances(entry)
        self.panels = [
            PanelArray(sub.data["kwp"], sub.data["tilt"], sub.data["azimuth"])
            for sub in entry.subentries.values()
            if sub.subentry_type == PANELS
        ]

    async def async_start(self) -> None:
        prefs = await async_preferences(self.hass)
        if not self.panels and has_solar(prefs):
            raise ConfigEntryError(translation_domain=DOMAIN, translation_key="panels_required")
        # Reads certificates from disk, so not in the event loop.
        self.weather = await self.hass.async_add_executor_job(
            partial(WeatherService, WEATHER_URL, past_url=PAST_WEATHER_URL)
        )
        if self.config_entry.data.get("contract") == "dynamic":
            self.market = await self.hass.async_add_executor_job(Market)
        kept = await self._store.async_load() or {}
        self._kept = {key: kept.get(key, {}) for key in ("started", "reminded", "forecasts")}
        await self.async_config_entry_first_refresh()

        async def refresh(_: datetime) -> None:
            await self.async_refresh()

        # Home Assistant needs a moment after each quarter to add up its totals.
        self.config_entry.async_on_unload(
            async_track_time_change(self.hass, refresh, minute=[1, 16, 31, 46], second=10)
        )

    async def async_stop(self) -> None:
        await self._store.async_save(self._kept)
        await self.hass.async_add_executor_job(self.weather.close)
        if self.market:
            await self.hass.async_add_executor_job(self.market.close)

    # ------------------------------------------------------------------ what people do

    async def async_started(self, appliance: str) -> None:
        self._kept["started"][appliance] = int(time.time())
        self._save()
        await self.async_refresh()

    async def async_not_started(self, appliance: str) -> None:
        self._kept["started"].pop(appliance, None)
        self._save()
        await self.async_refresh()

    def is_time(self, appliance: str, now: float) -> bool:
        """Whether this is the moment to turn it on."""
        advice = self.data.advice.soon.get(appliance)
        return bool(
            advice and advice.reason in TIMELY and advice.best and advice.best.start - now <= AHEAD
        )

    def last_told(self, appliance: str) -> int:
        """When someone last started it or heard that it is time."""
        return max(self._kept[key].get(appliance, 0) for key in ("started", "reminded"))

    @callback
    def told(self, appliance: str, now: int) -> None:
        self._kept["reminded"][appliance] = now
        self._save()

    @callback
    def _save(self) -> None:
        self._store.async_delay_save(lambda: self._kept, 5)

    # ------------------------------------------------------------------ calculating

    async def _async_update_data(self) -> Result:
        now = int(time.time())
        settings = self.config_entry.data
        meters = {kind: settings[kind] for kind in DEVICES if settings.get(kind)}
        try:
            prefs = await async_preferences(self.hass)
            history, loads = await async_read(self.hass, prefs, meters, now)
        except BridgeError as exc:
            raise UpdateFailed(translation_domain=DOMAIN, translation_key=exc.code) from exc
        tz = dt_util.get_default_time_zone()
        place = self.hass.config.latitude, self.hass.config.longitude
        result = await self.hass.async_add_executor_job(
            self._calculate, history, loads, meters, place, tz, now
        )
        result = replace(result, battery=_has(prefs, "battery"))
        self._report("no_readings", now - max(history, default=0) > SILENT)
        self._report("no_prices", self.market is not None and result.prices is None)
        if ahead := day_ahead(result.forecast, tz, now):
            day, series = ahead
            self._kept["forecasts"][day] = series
            oldest = (
                datetime.fromtimestamp(now, tz).date() - timedelta(days=KEEP_DAYS)
            ).isoformat()
            self._kept["forecasts"] = {
                d: s for d, s in self._kept["forecasts"].items() if d >= oldest
            }
            self._save()
        return result

    @callback
    def _report(self, problem: str, there: bool) -> None:
        """Shows a problem under Settings > Repairs, until it is over."""
        of = f"{problem}-{self.config_entry.entry_id}"
        if there:
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                of,
                is_fixable=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key=problem,
            )
        else:
            ir.async_delete_issue(self.hass, DOMAIN, of)

    def _calculate(self, history, loads, meters, place, tz: ZoneInfo, now: int) -> Result:
        today = datetime.fromtimestamp(now, tz).date()
        learned = {}
        for kind, meter in meters.items():
            # Learning reads a year, and one more day hardly changes the result.
            basis = meter, today, place
            if self._learned.get(kind, (None,))[0] != basis:
                try:
                    learnt = learn(kind, loads[kind], self.weather, place, tz, now)
                except WeatherUnavailable:
                    continue  # tried again in the next round
                if learnt is None:
                    continue
                self._learned[kind] = basis, learnt
            learned[kind] = self._learned[kind][1]
        limit = self.config_entry.data.get("inverter_max_w")
        forecast = make_forecast(
            history, loads, learned, self.panels, limit, self.weather, place, tz, now
        )
        recent = midnight(today - timedelta(days=1), tz)
        market = self.market.get(tz, now) if self.market else {}
        quarters = range(recent, forecast.slots[-1] + SLOT, SLOT)
        prices = make_prices(self.config_entry.data, quarters, market, tz)
        if self.market and prices is None:
            # With prices that change, advice on the sun alone can be the wrong way round.
            advice = Days({}, {}, {})
        else:
            advice = advise_days(self.loads, self._kept["started"], forecast, tz, now, prices)
        return Result(
            now,
            forecast,
            advice,
            judge(self._kept["forecasts"], history, loads, tz, now),
            {ts: m for ts, m in history.items() if ts >= recent},
            {kind: {ts: wh for ts, wh in w.items() if ts >= recent} for kind, w in loads.items()},
            prices,
            max(market) + SLOT if market else None,
        )


def _has(prefs: Mapping, kind: str) -> bool:
    return any(source["type"] == kind for source in prefs.get("energy_sources", []))


def has_solar(prefs: Mapping) -> bool:
    return _has(prefs, "solar")


def _appliances(entry: ConfigEntry) -> list[Load]:
    def at(text: str | None) -> clock | None:
        return clock.fromisoformat(text) if text else None

    found = []
    for sub in entry.subentries.values():
        if sub.subentry_type != APPLIANCE:
            continue
        data = sub.data
        free = at(data.get("free_from")), at(data.get("free_until"))
        found.append(
            Load(
                sub.subentry_id,
                sub.title,
                programme(data["kind"], int(data["duration_min"]), data["energy_kwh"]),
                at(data.get("earliest_start")),
                at(data.get("ready_by")),
                data["kind"],
                free if all(free) else None,
                # The other one may have been removed.
                data["after"] if data.get("after") in entry.subentries else None,
            )
        )
    return sorted(found, key=lambda load: (load.name, load.id))


def advice_of(result: Result, day: str, appliance: str) -> Advice | None:
    return getattr(result.advice, day).get(appliance)
