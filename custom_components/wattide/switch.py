"""Pauses the switching of the boiler."""

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .entity import HomeEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities) -> None:
    if entry.runtime_data.plug:
        async_add_entities([BoilerSwitch(entry.runtime_data, "boiler_automatic")])


class BoilerSwitch(HomeEntity, SwitchEntity):
    """Off means that Wattide leaves the plug as it is."""

    @property
    def is_on(self) -> bool:
        return not self.coordinator.paused

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.async_pause(False)

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_pause(True)
