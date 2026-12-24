"""Draws the forecast in the energy dashboard of Home Assistant."""

from datetime import UTC, datetime

from homeassistant.core import HomeAssistant

from .core.forecast import SLOT_HOURS


async def async_get_solar_forecast(hass: HomeAssistant, config_entry_id: str) -> dict | None:
    entry = hass.config_entries.async_get_entry(config_entry_id)
    coordinator = getattr(entry, "runtime_data", None)
    if coordinator is None or coordinator.data is None:
        return None
    hours: dict[int, float] = {}
    for ts, watts in coordinator.data.forecast.solar.items():
        hours[ts // 3600 * 3600] = hours.get(ts // 3600 * 3600, 0.0) + watts * SLOT_HOURS
    return {
        "wh_hours": {datetime.fromtimestamp(ts, UTC).isoformat(): wh for ts, wh in hours.items()}
    }
