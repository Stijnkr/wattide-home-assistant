"""Whether it is time to turn on an appliance, for automations."""

from __future__ import annotations

import time
from datetime import timedelta

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval

from .entity import ApplianceEntity, add_appliances


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities) -> None:
    coordinator = entry.runtime_data
    add_appliances(
        coordinator,
        async_add_entities,
        lambda sub: [
            NowSensor(coordinator, sub, "start_now"),
            *(
                [LoadedSensor(coordinator, sub, "loaded")]
                if sub.subentry_id in coordinator.starters
                else []
            ),
        ],
    )


class LoadedSensor(ApplianceEntity, BinarySensorEntity):
    """Whether it was filled, so that Wattide starts it."""

    @property
    def is_on(self) -> bool:
        return self.appliance in self.coordinator.loaded


class NowSensor(ApplianceEntity, BinarySensorEntity):
    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()

        @callback
        def look(_) -> None:
            self.async_write_ha_state()

        # The moment can come in between two forecasts.
        self.async_on_remove(async_track_time_interval(self.hass, look, timedelta(minutes=1)))

    @property
    def is_on(self) -> bool:
        return self.coordinator.is_time(self.appliance, time.time())
