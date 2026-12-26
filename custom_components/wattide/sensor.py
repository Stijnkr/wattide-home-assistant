"""The forecast of tomorrow, how good forecasts are, and the best start of every appliance."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .boiler import BOILER
from .const import DEVICES
from .coordinator import WattideCoordinator, advice_of
from .core.forecast import SLOT_HOURS
from .entity import ApplianceEntity, HomeEntity, add_appliances


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities) -> None:
    coordinator: WattideCoordinator = entry.runtime_data
    solar = ["solar"] if coordinator.panels else []
    kinds = [*solar, "use", *(kind for kind in DEVICES if entry.data.get(kind))]
    async_add_entities(
        sensor(coordinator, kind) for sensor in (TomorrowSensor, ErrorSensor) for kind in kinds
    )
    add_appliances(
        coordinator,
        async_add_entities,
        lambda sub: [StartSensor(coordinator, sub, day) for day in ("today", "tomorrow")],
    )
    if entry.data.get(BOILER):
        async_add_entities(BoilerSensor(coordinator, day) for day in ("today", "tomorrow"))


class EnergySensor(HomeEntity, SensorEntity):
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 1


class TomorrowSensor(EnergySensor):
    _attr_device_class = SensorDeviceClass.ENERGY

    def __init__(self, coordinator: WattideCoordinator, kind: str) -> None:
        super().__init__(coordinator, f"{kind}_tomorrow")
        self._kind = kind

    @property
    def native_value(self) -> float | None:
        found = self.coordinator.data.forecast
        if self._kind == "solar" and found.source == "none":
            return None
        if self._kind == "use" and not found.use_learned:
            return None  # a guess until there are readings of a few days
        series = {"solar": found.solar, "use": found.use, **found.parts}.get(self._kind)
        if series is None:  # still learning
            return None
        tomorrow = dt_util.now().date() + timedelta(days=1)
        tz = dt_util.get_default_time_zone()
        watts = (w for ts, w in series.items() if datetime.fromtimestamp(ts, tz).date() == tomorrow)
        return round(sum(watts) * SLOT_HOURS / 1000, 3)


class ErrorSensor(EnergySensor):
    """How far the forecast of a day ahead was off, on average over two weeks."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: WattideCoordinator, kind: str) -> None:
        super().__init__(coordinator, f"{kind}_error")
        self._kind = kind

    @property
    def native_value(self) -> float | None:
        found = self.coordinator.data.quality.get(self._kind)
        return found and round(found.error_kwh, 3)

    @property
    def extra_state_attributes(self) -> dict | None:
        found = self.coordinator.data.quality.get(self._kind)
        return found and {
            "days": found.days,
            "measured_kwh": round(found.measured_kwh, 2),
            "day_before_error_kwh": round(found.day_before_error_kwh, 2),
            "limit_kwh": round(found.limit_kwh, 2),
            "good": found.good,
        }


class _Start(SensorEntity):
    """When something starts on a day, with the reason."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _day: str
    appliance: str

    @property
    def _advice(self):
        return advice_of(self.coordinator.data, self._day, self.appliance)

    @property
    def native_value(self) -> datetime | None:
        advice = self._advice
        if advice is None:
            return None
        if advice.running:
            return datetime.fromtimestamp(advice.running[0], UTC)
        return advice.best and datetime.fromtimestamp(advice.best.start, UTC)

    @property
    def extra_state_attributes(self) -> dict:
        advice = self._advice
        if advice is None:
            data = self.coordinator.data
            if wait := data.waits.get(self._day, {}).get(self.appliance):
                return {"reason": wait.reason}
            return {"reason": "unknown_price" if data.no_prices else "unknown_sun"}
        found: dict = {"reason": advice.reason}
        if advice.running:
            found["ready"] = _iso(advice.running[1])
        if advice.best:
            found |= {
                "latest_start": _iso(advice.latest_start),
                "ready": _iso(advice.best.end),
                "solar_share": round(advice.best.solar_share * 100),
                "paid_kwh": round(advice.best.paid_kwh, 2),
            }
            if advice.saves is not None and not self.coordinator.data.battery:
                found["cost"] = round(advice.best.cost, 2)
                found["saves"] = round(advice.saves, 2)
            if until := self.coordinator.data.prices_until:
                found["price_known"] = advice.best.end <= until
        return found


class StartSensor(_Start, ApplianceEntity):
    def __init__(self, coordinator: WattideCoordinator, sub, day: str) -> None:
        super().__init__(coordinator, sub, f"start_{day}")
        self._day = day


class BoilerSensor(_Start, HomeEntity):
    appliance = BOILER

    def __init__(self, coordinator: WattideCoordinator, day: str) -> None:
        super().__init__(coordinator, f"boiler_start_{day}")
        self._day = day


def _iso(ts: int) -> str:
    return dt_util.as_local(datetime.fromtimestamp(ts, UTC)).isoformat()
