"""Wattide inside Home Assistant: when to run appliances on your own solar power."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType

from . import reminders
from .const import DOMAIN
from .coordinator import WattideCoordinator
from .costs_page import async_setup_costs
from .earned_page import async_setup_earned
from .machine import Machine
from .panel import async_hide_page, async_setup_page, async_show_page
from .plug import Plug

PLATFORMS = [Platform.BINARY_SENSOR, Platform.BUTTON, Platform.SENSOR, Platform.SWITCH]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    await async_setup_page(hass)
    async_setup_costs(hass)
    async_setup_earned(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    # Before anything that takes time, so no change made in the meantime is missed.
    entry.async_on_unload(entry.add_update_listener(_async_changed))
    coordinator = WattideCoordinator(hass, entry)
    await coordinator.async_start()
    entry.runtime_data = coordinator
    reminders.async_setup(hass, coordinator)
    if coordinator.plug:
        Plug(hass, coordinator).async_start()
    for of in coordinator.starters:
        Machine(hass, coordinator, entry.subentries[of]).async_start()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await async_show_page(hass)
    return True


async def _async_changed(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.async_stop()
        if entry.disabled_by:
            async_hide_page(hass)
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    async_hide_page(hass)
    await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}").async_remove()
