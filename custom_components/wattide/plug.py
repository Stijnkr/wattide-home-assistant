"""Switches the plug of the boiler, once someone chose it in the settings.

Home Assistant has the last word on what the plug does. When it changes to something that Wattide
didn't want, a person or another automation did that, and Wattide keeps off until the next day.
"""

from __future__ import annotations

import logging
import time
from datetime import datetime, timedelta

from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from homeassistant.util import dt as dt_util

from .boiler import BOILER, is_heating
from .coordinator import WattideCoordinator

log = logging.getLogger(__name__)

KNOWN = {STATE_ON: True, STATE_OFF: False}
# A plug that doesn't follow for this long is broken or out of reach.
STUCK = 30 * 60


class Plug:
    def __init__(self, hass: HomeAssistant, coordinator: WattideCoordinator) -> None:
        self._hass = hass
        self._coordinator = coordinator
        self._entity = coordinator.plug
        self._wanted: bool | None = None
        self._differs_since: int | None = None
        self._busy = False

    @callback
    def async_start(self) -> None:
        entry = self._coordinator.config_entry
        entry.async_on_unload(
            async_track_state_change_event(self._hass, self._entity, self._changed)
        )
        entry.async_on_unload(
            async_track_time_interval(self._hass, self._look, timedelta(minutes=1))
        )
        entry.async_on_unload(self._coordinator.async_add_listener(self._updated))

    @callback
    def _updated(self) -> None:
        if self._coordinator.paused:
            self._wanted = None
        elif self._wanted is None:  # someone may have made it automatic again
            self._hass.async_create_task(self._look())

    @callback
    def _changed(self, event: Event) -> None:
        before, after = event.data["old_state"], event.data["new_state"]
        if self._wanted is None or not before or not after:
            return
        # A plug that comes back after a power cut is not a person.
        was, is_on = KNOWN.get(before.state), KNOWN.get(after.state)
        if was is None or is_on is None or was == is_on or is_on == self._wanted:
            return
        self._wanted = None
        self._coordinator.turn.use_by_hand(int(time.time()), dt_util.get_default_time_zone())
        self._coordinator.async_keep_turn()
        self._hass.async_create_task(self._coordinator.async_refresh())

    async def _look(self, _: datetime | None = None) -> None:
        if self._busy or self._coordinator.paused:
            return
        self._busy = True  # a plug can take long to answer
        try:
            await self._decide()
        finally:
            self._busy = False

    async def _decide(self) -> None:
        coordinator = self._coordinator
        now = int(time.time())
        tz = dt_util.get_default_time_zone()
        today = datetime.fromtimestamp(now, tz).date()
        data, turn = coordinator.data, coordinator.turn
        planned = None
        # Right after midnight the last forecast still speaks of yesterday.
        if datetime.fromtimestamp(data.made, tz).date() == today:
            advice = data.advice.today.get(BOILER)
            planned = advice.best.start if advice and advice.best else None
        state = self._hass.states.get(self._entity)
        is_on = KNOWN.get(state.state) if state else None
        before = turn.start, turn.over
        self._wanted = turn.look(
            now,
            tz,
            planned,
            coordinator.boiler_hours_of(today, tz),
            coordinator.boiler_on_for,
            bool(is_on),
            is_heating(data.used.get(BOILER, {}), now),
        )
        changed = before != (turn.start, turn.over)
        # Now and then is enough for how long it was on. That spares the memory card.
        coordinator.async_keep_turn(changed or not turn.over and now // 60 % 15 == 0)
        await self._switch(is_on, now)
        if changed:
            await coordinator.async_refresh()

    async def _switch(self, is_on: bool | None, now: int) -> None:
        if self._wanted is None or is_on == self._wanted:
            self._differs_since = None
            self._coordinator.report("boiler_switch", False)
            return
        self._differs_since = self._differs_since or now
        self._coordinator.report("boiler_switch", now - self._differs_since >= STUCK)
        if is_on is None:
            return  # out of reach, and looked at again in a minute
        try:
            await self._hass.services.async_call(
                "homeassistant",
                "turn_on" if self._wanted else "turn_off",
                {"entity_id": self._entity},
                blocking=True,
            )
        except HomeAssistantError as exc:
            log.warning("The boiler could not be switched: %s", exc)
