"""What all entities of Wattide share."""

from homeassistant.config_entries import ConfigSubentry
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import WattideCoordinator


class HomeEntity(CoordinatorEntity[WattideCoordinator]):
    """Belongs to the whole home."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: WattideCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry_id = coordinator.config_entry.entry_id
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry_id}-{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)}, name="Wattide", entry_type=DeviceEntryType.SERVICE
        )


class ApplianceEntity(CoordinatorEntity[WattideCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: WattideCoordinator, sub: ConfigSubentry, key: str) -> None:
        super().__init__(coordinator)
        self.appliance = sub.subentry_id
        self._attr_translation_key = key
        self._attr_unique_id = f"{sub.subentry_id}-{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, sub.subentry_id)},
            name=sub.title,
            entry_type=DeviceEntryType.SERVICE,
        )


def add_appliances(coordinator: WattideCoordinator, async_add_entities, make) -> None:
    """`make` gives the entities of one appliance."""
    # Only those that were there when the forecast was made. Adding another one loads all again.
    for load in coordinator.loads:
        if sub := coordinator.config_entry.subentries.get(load.id):
            async_add_entities(make(sub), config_subentry_id=load.id)
