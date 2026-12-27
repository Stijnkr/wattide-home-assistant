"""Starts a machine that someone loaded, at the best moment and with the chosen programme.

Only for an appliance of which someone chose the device in its settings. Wattide doesn't talk to
machines itself, but uses the entities of the integration that does. `starter.py` decides when.
"""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import astuple, dataclass
from datetime import datetime, timedelta

from homeassistant.config_entries import ConfigSubentry
from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval

from .coordinator import WattideCoordinator
from .reminders import async_tell
from .starter import Step

log = logging.getLogger(__name__)

# The integrations of which Wattide knows the entities.
INTEGRATIONS = ("localthings",)
KNOWN = {STATE_ON: True, STATE_OFF: False}
# How long a machine may take to show the programme that was asked for (s).
SHOWS_WITHIN = 40


@dataclass(frozen=True)
class Controls:
    """The entities of one machine."""

    start: str
    remote: str
    running: str
    programme: str | None = None
    temperature: str | None = None


def find_controls(hass: HomeAssistant, device: str) -> Controls | None:
    """None when this device can't be started from here."""
    found = {}
    for entity in er.async_entries_for_device(er.async_get(hass), device):
        if entity.platform not in INTEGRATIONS:
            continue
        key = entity.translation_key or ""
        match entity.domain, key:
            case "button", "start":
                found["start"] = entity.entity_id
            case "binary_sensor", "remote_control":
                found["remote"] = entity.entity_id
            case "binary_sensor", "cycle_active":
                found["running"] = entity.entity_id
            case "select", "wash_temperature":
                found["temperature"] = entity.entity_id
            # Its name tells which table of programmes the machine has.
            case "select", _ if key == "cycle" or key.startswith(("washer_cycle", "dryer_cycle")):
                found["programme"] = entity.entity_id
    return Controls(**found) if {"start", "remote", "running"} <= found.keys() else None


class Machine:
    def __init__(
        self, hass: HomeAssistant, coordinator: WattideCoordinator, sub: ConfigSubentry
    ) -> None:
        self._hass = hass
        self._coordinator = coordinator
        self._sub = sub
        self._of = sub.subentry_id
        self._controls: Controls | None = None
        self._busy = False

    @callback
    def async_start(self) -> None:
        entry = self._coordinator.config_entry
        # Its integration may still be loading, and entities can get another name.
        entry.async_on_unload(
            async_track_time_interval(self._hass, self._look, timedelta(minutes=1))
        )
        self._stop_following = None
        entry.async_on_unload(lambda: self._stop_following and self._stop_following())
        self._find()

    @callback
    def _find(self) -> Controls | None:
        found = find_controls(self._hass, self._sub.data["device"])
        if found != self._controls:
            if self._stop_following:
                self._stop_following()
                self._stop_following = None
            self._controls = found
            if found:
                self._stop_following = async_track_state_change_event(
                    self._hass, [found.remote, found.running], self._changed
                )
        return found

    async def _changed(self, _: Event) -> None:
        await self._look()

    def _is_on(self, entity: str) -> bool | None:
        state = self._hass.states.get(entity)
        return KNOWN.get(state.state) if state else None

    async def _look(self, _: datetime | None = None) -> None:
        if self._busy:
            return
        self._busy = True  # a machine can take long to answer
        try:
            await self._decide()
        finally:
            self._busy = False

    async def _decide(self) -> None:
        coordinator, controls = self._coordinator, self._find()
        starter = coordinator.starters[self._of]
        now = int(time.time())
        advice = coordinator.data.advice.soon.get(self._of)
        best = advice.best.start if advice and advice.best else None
        remote = controls and self._is_on(controls.remote)
        running = controls and self._is_on(controls.running)
        before = astuple(starter)
        step = starter.look(now, remote, running, best)
        after = astuple(starter)
        if before != after:
            coordinator.async_keep_starters()
        match step:
            case Step.START:
                await self._begin(controls)
            case Step.BEGAN | Step.BEGAN_BY_HAND:
                coordinator.report("machine", False, self._of, self._sub.title)
                await coordinator.async_started(self._of)
                if step is Step.BEGAN:
                    await async_tell(self._hass, coordinator, self._of, "began")
            case Step.FAILED:
                coordinator.report("machine", True, self._of, self._sub.title)
                await coordinator.async_refresh()
                await async_tell(self._hass, coordinator, self._of, "failed")
            case Step.LOADED:
                coordinator.report("machine", False, self._of, self._sub.title)
                await coordinator.async_refresh()
            case Step.UNLOADED:
                await coordinator.async_refresh()
            case Step.FINISHED:
                await async_tell(self._hass, coordinator, self._of, "finished")

    async def _begin(self, controls: Controls) -> None:
        """Another programme can ruin the laundry, so without the chosen one it doesn't start."""
        try:
            for entity, wanted in (
                (controls.programme, self._sub.data.get("programme")),
                # Choosing a programme also sets its usual temperature.
                (controls.temperature, self._sub.data.get("temperature")),
            ):
                if wanted and not await self._choose(entity, wanted):
                    log.warning("%s doesn't take %s, so it is not on", self._sub.title, wanted)
                    return
            # Choosing took a while. Who turned remote control off in the meantime is right.
            if self._is_on(controls.remote) and not self._is_on(controls.running):
                await self._call("button", "press", controls.start)
        except HomeAssistantError as exc:
            log.warning("%s could not be started: %s", self._sub.title, exc)

    async def _choose(self, entity: str | None, wanted: str) -> bool:
        def shows() -> bool:
            state = self._hass.states.get(entity)
            return state is not None and state.state == wanted

        if entity is None:
            return False
        if shows():
            return True
        changed = asyncio.Event()
        stop = async_track_state_change_event(self._hass, entity, lambda _: changed.set())
        try:
            await self._call("select", "select_option", entity, option=wanted)
            async with asyncio.timeout(SHOWS_WITHIN):
                while not shows():
                    await changed.wait()
                    changed.clear()
        except TimeoutError:
            return False
        finally:
            stop()
        return True

    async def _call(self, domain: str, service: str, entity: str, **data) -> None:
        await self._hass.services.async_call(
            domain, service, {"entity_id": entity} | data, blocking=True
        )
