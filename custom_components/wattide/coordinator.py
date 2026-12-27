"""Makes a new forecast and advice every quarter of an hour, and remembers what it needs."""

from __future__ import annotations

import logging
import time
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field, replace
from datetime import date, datetime, timedelta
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

from .boiler import BOILER, SUNNY, Boiler, find_boiler, with_plan, without
from .const import APPLIANCE, DEVICES, DOMAIN, PANELS, PAST_WEATHER_URL, WEATHER_URL
from .core.forecast import Measured
from .core.measurements import midnight
from .core.meters import BridgeError
from .core.planner import Advice, Load, Prices, programme
from .core.schemas import SLOT, PanelArray
from .core.weather import WeatherService, WeatherUnavailable
from .delay import usual
from .engine import Days, Forecast, Learned, learn, make_forecast
from .prices import Market, make_prices
from .quality import Quality, day_ahead, judge
from .readings import async_preferences, async_read
from .rhythm import Habit, Turns, Wait, measured_per_week, runs_of, take_turns
from .starter import Starter
from .stats import always_on, past_days
from .turn import Hours, Turn, hours_of

log = logging.getLogger(__name__)

KEEP_DAYS = 35
KEEP_TURNS = 400 * 86400
KEPT = "started", "reminded", "forecasts", "skipped", "boiler", "starters", "turns"
# How long the plug of a boiler is on every day, at least.
BOILER_ON = 3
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
    # Why an appliance has no turn on a day.
    waits: Mapping[str, Mapping[str, Wait]] = field(default_factory=dict)
    # When each appliance last started, and how often it does.
    started: Mapping[str, int] = field(default_factory=dict)
    per_week: Mapping[str, float] = field(default_factory=dict)
    # Whether the advice is missing because the prices are.
    no_prices: bool = False
    week: list[dict] = field(default_factory=list)
    always_on_w: float | None = None
    # The boiler, when its heating can be planned, and the forecast as it heats without that plan.
    boiler: Load | None = None
    unplanned: Forecast | None = None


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
        self.habits = _habits(entry)
        # Those with a meter of their own tell by themselves when they run.
        self.own_meters = {
            load.id: meter
            for load in self.loads
            if (meter := entry.subentries[load.id].data.get("meter"))
        }
        # What the delay button of each can do. Those that Wattide starts don't need it.
        self.delays = {
            load.id: "none" if data.get("device") else data.get("delay") or usual(load.kind)
            for load in self.loads
            for data in (entry.subentries[load.id].data,)
        }
        self.panels = [
            PanelArray(sub.data["kwp"], sub.data["tilt"], sub.data["azimuth"])
            for sub in entry.subentries.values()
            if sub.subentry_type == PANELS
        ]
        # Choosing the plug is the permission to switch it.
        self.plug: str | None = entry.data.get("boiler_switch")
        self.boiler_on_for = int(entry.data.get("boiler_on", BOILER_ON) * 3600)
        self.turn = Turn()
        # Choosing the device of an appliance is the permission to start it.
        self.starters = {
            load.id: Starter()
            for load in self.loads
            if entry.subentries[load.id].data.get("device")
        }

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
        self._kept = {key: kept.get(key, {}) for key in KEPT}
        self._new_plug = self.plug and self._kept["boiler"].get("plug") != self.plug
        if not self._new_plug:
            self.turn = Turn(**self._kept["boiler"].get("turn", {}))
            if "turn" in self._kept["boiler"] and "since" not in self._kept["boiler"]:
                # It switched already before this was kept. Its last turn is all that is known.
                day = date.fromisoformat(self.turn.day) if self.turn.day else dt_util.now().date()
                since = midnight(day, dt_util.get_default_time_zone())
                self._kept["boiler"]["since"] = since
        if self._new_plug:
            self._kept["boiler"]["since"] = int(time.time())
        for of, ts in self._kept["started"].items():
            self._add_turn(of, ts)
        for of in self.starters:
            kept = self._kept["starters"].get(of, {})
            # Another machine has nothing to do with what the former one did.
            if kept.get("device") == self._device(of):
                self.starters[of] = Starter(**kept["starter"])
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
        self._add_turn(appliance, self._kept["started"][appliance])
        self._kept["skipped"].pop(appliance, None)
        self._save()
        await self.async_refresh()

    async def async_not_started(self, appliance: str) -> None:
        undone = self._kept["started"].pop(appliance, None)
        turns = self._kept["turns"].get(appliance, [])
        self._kept["turns"][appliance] = [ts for ts in turns if ts != undone]
        self._save()
        await self.async_refresh()

    def _add_turn(self, appliance: str, start: int) -> None:
        turns = {*self._kept["turns"].get(appliance, []), start}
        self._kept["turns"][appliance] = sorted(ts for ts in turns if ts >= start - KEEP_TURNS)

    def turns_of(self, appliance: str) -> list[int]:
        """When it started, as people or its machine told."""
        return self._kept["turns"].get(appliance, [])

    @property
    def plug_since(self) -> int:
        """When Wattide began to switch the boiler."""
        return self._kept["boiler"].get("since", int(time.time()))

    async def async_skip(self, appliance: str, skip: bool) -> None:
        """Not today, or after all."""
        if skip:
            self._kept["skipped"][appliance] = dt_util.now().date().isoformat()
        else:
            self._kept["skipped"].pop(appliance, None)
        self._save()
        await self.async_refresh()

    @property
    def paused(self) -> bool:
        return bool(self._kept["boiler"].get("paused"))

    async def async_pause(self, paused: bool) -> None:
        """Whether Wattide leaves the plug of the boiler alone. After that it starts afresh."""
        self._kept["boiler"]["paused"] = paused
        if paused:
            self.turn.over = True
        else:
            self.turn.take_over(self.boiler_on_for)
        self.async_keep_turn()
        await self.async_refresh()

    @callback
    def async_keep_turn(self, write: bool = True) -> None:
        self._kept["boiler"] |= {"plug": self.plug, "turn": asdict(self.turn)}
        if write:
            self._save()

    def _device(self, appliance: str) -> str:
        return self.config_entry.subentries[appliance].data["device"]

    @callback
    def async_keep_starters(self) -> None:
        self._kept["starters"] = {
            of: {"device": self._device(of), "starter": asdict(starter)}
            for of, starter in self.starters.items()
        }
        self._save()

    @property
    def loaded(self) -> set[str]:
        """The appliances that someone filled, and that start by themselves."""
        return {of for of, starter in self.starters.items() if starter.loaded}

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
            every = meters | self.own_meters
            history, loads = await async_read(self.hass, prefs, every, now)
        except BridgeError as exc:
            raise UpdateFailed(translation_domain=DOMAIN, translation_key=exc.code) from exc
        tz = dt_util.get_default_time_zone()
        place = self.hass.config.latitude, self.hass.config.longitude
        result = await self.hass.async_add_executor_job(
            self._calculate,
            history,
            {kind: loads[kind] for kind in meters},
            {of: loads[of] for of in self.own_meters},
            meters,
            place,
            tz,
            now,
            self.loaded,
        )
        result = replace(result, battery=_has(prefs, "battery"))
        self.report("no_readings", now - max(history, default=0) > SILENT)
        self.report("no_prices", self.market is not None and result.prices is None)
        if ahead := day_ahead(result.unplanned, tz, now):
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
    def report(self, problem: str, there: bool, about: str = "", name: str = "") -> None:
        """Shows a problem under Settings > Repairs, until it is over."""
        of = f"{problem}-{about or self.config_entry.entry_id}"
        if there:
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                of,
                is_fixable=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key=problem,
                translation_placeholders={"name": name} if name else None,
            )
        else:
            ir.async_delete_issue(self.hass, DOMAIN, of)

    def _calculate(
        self, history, loads, appliances, meters, place, tz: ZoneInfo, now: int, loaded: set[str]
    ) -> Result:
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
        started, habits = self._seen(appliances, now)
        unplanned = forecast
        boiler = None
        # With one price and no panels, no time is better than another.
        if BOILER in learned and (self.panels or self._price_changes()):
            boiler = find_boiler(
                forecast, loads[BOILER], self._boiler_hours(), tz, now, self._on_for
            )
        if boiler and self._new_plug:
            # Its own schedule may have heated it already.
            self._new_plug = False
            if boiler.done:
                self.turn.day = today.isoformat()
        if boiler and self._switches(now):
            boiler = self._with_plug(boiler, forecast.slots[0], today)
        # What is in the machine doesn't wait for another one.
        planned = [replace(x, after=None) if x.id in loaded else x for x in self.loads]
        if boiler:
            planned = [*planned, boiler.load]
            forecast = without(forecast)
            if boiler.started:
                started[BOILER] = boiler.started
        if self.market and prices is None:
            # With prices that change, advice on the sun alone can be the wrong way round.
            turns = Turns(Days({}, {}, {}))
            forecast, boiler = unplanned, None
        else:
            skipped = self._kept["skipped"]
            done = {BOILER} if boiler and boiler.done else ()
            turns = take_turns(
                planned, habits, started, skipped, forecast, tz, now, prices, done, loaded
            )
            if boiler and turns.days.tomorrow:
                forecast = with_plan(forecast, boiler, turns.days)
            else:  # without an idea of the sun there is no plan
                forecast, boiler = unplanned, None
        return Result(
            now,
            forecast,
            turns.days,
            judge(self._kept["forecasts"], history, loads, tz, now),
            {ts: m for ts, m in history.items() if ts >= recent},
            {kind: {ts: wh for ts, wh in w.items() if ts >= recent} for kind, w in loads.items()},
            prices,
            max(market) + SLOT if market else None,
            waits=turns.waits,
            started=started,
            per_week={of: habit.per_week for of, habit in habits.items() if habit.per_week},
            no_prices=self.market is not None and prices is None,
            week=past_days(history, loads, tz, now),
            always_on_w=always_on(history, loads, tz, now),
            boiler=boiler and boiler.load,
            unplanned=unplanned,
        )

    def _price_changes(self) -> bool:
        return self.config_entry.data.get("contract", "fixed") != "fixed"

    @property
    def _on_for(self) -> int:
        return self.boiler_on_for if self.plug and not self.paused else 0

    def _switches(self, now: int) -> bool:
        return bool(self.plug) and not self.paused and now >= self.turn.by_hand_until

    def _with_plug(self, boiler: Boiler, first: int, today: date) -> Boiler:
        """The plug tells more than the meter: whether it is on, and whether its turn is over."""
        if not self.turn.over:
            if boiler.done:  # hot, and only the plug is still on
                return boiler
            return replace(boiler, started=max(self.turn.start, first - boiler.takes + SLOT))
        return replace(boiler, done=self.turn.had(today) and not boiler.started)

    def boiler_hours_of(self, day: date, tz: ZoneInfo) -> Hours:
        return hours_of(self._boiler_hours(), self.boiler_on_for, day, tz)

    def _boiler_hours(self) -> tuple[clock | None, clock | None]:
        """Between which times the boiler may heat."""
        chosen = tuple(_at(self.config_entry.data.get(f"boiler_{of}")) for of in ("from", "until"))
        return SUNNY if chosen == (None, None) and self.panels else chosen

    def _seen(self, appliances, now: int) -> tuple[dict[str, int], dict[str, Habit]]:
        """What people said and what the meters of appliances show, put together."""
        started, habits = dict(self._kept["started"]), dict(self.habits)
        for load in self.loads:
            if not (used := appliances.get(load.id)):
                continue
            if runs := runs_of(load, used):
                started[load.id] = max(started.get(load.id, 0), runs[-1][0])
            if not habits[load.id].per_week:
                often = measured_per_week(runs, used, now)
                habits[load.id] = replace(habits[load.id], per_week=often)
        return started, habits


def _has(prefs: Mapping, kind: str) -> bool:
    return any(source["type"] == kind for source in prefs.get("energy_sources", []))


def has_solar(prefs: Mapping) -> bool:
    return _has(prefs, "solar")


def _at(text: str | None) -> clock | None:
    return clock.fromisoformat(text) if text else None


def _appliances(entry: ConfigEntry) -> list[Load]:
    found = []
    for sub in entry.subentries.values():
        if sub.subentry_type != APPLIANCE:
            continue
        data = sub.data
        free = _at(data.get("free_from")), _at(data.get("free_until"))
        found.append(
            Load(
                sub.subentry_id,
                sub.title,
                programme(data["kind"], int(data["duration_min"]), data["energy_kwh"]),
                _at(data.get("earliest_start")),
                _at(data.get("ready_by")),
                data["kind"],
                free if all(free) else None,
                # On another day they are not planned together.
                None if data.get("other_day") else _first(entry, data),
            )
        )
    return sorted(found, key=lambda load: (load.name, load.id))


def _first(entry: ConfigEntry, data: Mapping) -> str | None:
    """The appliance that comes before it, which may have been removed."""
    return data["after"] if data.get("after") in entry.subentries else None


def _habits(entry: ConfigEntry) -> dict[str, Habit]:
    return {
        of: Habit(
            sub.data.get("per_week"),
            _first(entry, sub.data) if sub.data.get("other_day") else None,
        )
        for of, sub in entry.subentries.items()
        if sub.subentry_type == APPLIANCE
    }


def advice_of(result: Result, day: str, appliance: str) -> Advice | None:
    return getattr(result.advice, day).get(appliance)
