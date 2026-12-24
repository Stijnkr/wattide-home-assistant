"""Wattide can't see what runs, so someone in the home says so."""

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .entity import ApplianceEntity, add_appliances


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities) -> None:
    coordinator = entry.runtime_data
    add_appliances(
        coordinator, async_add_entities, lambda sub: [StartedButton(coordinator, sub, "started")]
    )


class StartedButton(ApplianceEntity, ButtonEntity):
    async def async_press(self) -> None:
        await self.coordinator.async_started(self.appliance)
