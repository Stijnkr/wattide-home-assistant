"""The questions on the screen of Home Assistant."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.config_entries import (
    SOURCE_RECONFIGURE,
    ConfigFlow,
    ConfigSubentryFlow,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import selector

from .const import APPLIANCE, DEVICES, DOMAIN, PANELS
from .coordinator import BOILER_ON, has_solar
from .core.meters import BridgeRefused, find_sources, list_devices
from .delay import BUTTONS, usual
from .machine import INTEGRATIONS, find_controls
from .prices import LOW_FROM, LOW_UNTIL
from .readings import async_preferences

CONTRACTS = ["fixed", "day_night", "dynamic"]
# Usual minutes and kWh per turn, to start from. What is typical is wide, so people can change it.
USUAL = {
    "washing_machine": (120, 0.7),
    "dryer": (120, 1.5),
    "dishwasher": (180, 0.8),
    "car": (180, 10.0),
    "other": (120, 1.0),
}
# These make noise and shouldn't run while everybody sleeps, unless someone clears the times.
BY_DAY = {"washing_machine", "dryer", "dishwasher"}
PHONE = "mobile_app_"
BOILER_HOURS = "boiler_from", "boiler_until"


def _number(low: float, high: float, step: float | str, unit: str) -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=low, max=high, step=step, unit_of_measurement=unit, mode="box"
        )
    )


def _choice(options: dict[str, str]) -> selector.SelectSelector:
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=[{"value": value, "label": label} for value, label in options.items()],
            mode="dropdown",
        )
    )


PANEL_FIELDS = {
    # The limit catches who fills in 4000 watt.
    vol.Required("kwp"): _number(0.1, 100, 0.01, "kWp"),
    vol.Required("tilt", default=35): _number(0, 90, 1, "°"),
    vol.Required("azimuth", default=180): _number(0, 360, 1, "°"),
}


def _panel_title(data: dict) -> str:
    return f"{data['kwp']:g} kWp, {data['azimuth']:g}°"


async def _home_fields(hass: HomeAssistant, prefs) -> dict:
    fields: dict = {
        vol.Required("contract", default="fixed"): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=CONTRACTS, mode="dropdown", translation_key="contract"
            )
        )
    }
    if has_solar(prefs):
        fields[vol.Optional("inverter_max_w")] = _number(1, 1_000_000, 1, "W")
    if devices := list_devices(prefs):
        fields |= {vol.Optional(kind): _choice(devices) for kind in DEVICES}
        fields |= {vol.Optional(of): selector.TimeSelector() for of in BOILER_HOURS}
        fields[vol.Optional("boiler_switch")] = selector.EntitySelector(
            selector.EntitySelectorConfig(domain=["switch", "input_boolean"])
        )
        fields[vol.Required("boiler_on", default=BOILER_ON)] = _number(1, 12, 0.5, "h")
    phones = {
        name: name.removeprefix(PHONE).replace("_", " ").capitalize()
        for name in sorted(hass.services.async_services_for_domain("notify"))
        if name.startswith(PHONE)
    }
    if phones:
        fields[vol.Optional("phone")] = _choice(phones)
    return fields


def _price_fields(contract: str, solar: bool) -> dict:
    def euro(low: float = 0) -> selector.NumberSelector:
        return _number(low, 2, "any", "€/kWh")

    if contract == "dynamic":
        # Energy tax of 2027 with VAT, and about 2 cents for the supplier.
        fields = {vol.Required("surcharge", default=0.13): euro()}
        if solar:
            fields[vol.Required("feed_in_cost", default=0)] = euro()
        return fields
    if contract == "day_night":
        fields = {
            vol.Required("price"): euro(),
            vol.Required("price_low"): euro(),
            vol.Required("low_from", default=LOW_FROM): selector.TimeSelector(),
            vol.Required("low_until", default=LOW_UNTIL): selector.TimeSelector(),
        }
    else:
        fields = {vol.Optional("price"): euro()}
    if solar:
        fields[vol.Optional("feed_in")] = euro(-1)
    return fields


def _problem(data: dict) -> str | None:
    chosen = [data[kind] for kind in DEVICES if data.get(kind)]
    if len(chosen) != len(set(chosen)):
        return "same_meter"
    # Without its meter nobody would notice that the water stays cold.
    return "boiler_meter" if data.get("boiler_switch") and not data.get("boiler") else None


class WattideFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._home: dict = {}
        self._panels: dict | None = None

    @classmethod
    @callback
    def async_get_supported_subentry_types(cls, config_entry) -> dict:
        return {APPLIANCE: ApplianceFlow, PANELS: PanelsFlow}

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        prefs = await async_preferences(self.hass)
        try:
            find_sources(prefs, complete=True)
        except BridgeRefused as exc:
            return self.async_abort(reason=exc.code)
        errors = {}
        if user_input is not None:
            if not (problem := _problem(user_input)):
                names = {str(key) for key in PANEL_FIELDS}
                self._panels = {k: v for k, v in user_input.items() if k in names}
                self._home = {k: v for k, v in user_input.items() if k not in names}
                return await self.async_step_price()
            errors["base"] = problem
        panels = PANEL_FIELDS if has_solar(prefs) else {}
        schema = vol.Schema(panels | await _home_fields(self.hass, prefs))
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )

    async def async_step_reconfigure(self, user_input=None):
        entry = self._get_reconfigure_entry()
        errors = {}
        if user_input is not None:
            if not (problem := _problem(user_input)):
                self._home = user_input
                return await self.async_step_price()
            errors["base"] = problem
        prefs = await async_preferences(self.hass)
        schema = vol.Schema(await _home_fields(self.hass, prefs))
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(schema, user_input or entry.data),
            errors=errors,
        )

    async def async_step_price(self, user_input=None):
        again = self.source == SOURCE_RECONFIGURE
        if user_input is not None:
            data = self._home | user_input
            if again:
                return self.async_update_and_abort(self._get_reconfigure_entry(), data=data)
            panels = self._panels and {
                "subentry_type": PANELS,
                "data": self._panels,
                "title": _panel_title(self._panels),
                "unique_id": None,
            }
            return self.async_create_entry(
                title="Wattide", data=data, subentries=[panels] if panels else []
            )
        contract = self._home["contract"]
        fields = _price_fields(contract, has_solar(await async_preferences(self.hass)))
        known = self._get_reconfigure_entry().data if again else None
        return self.async_show_form(
            step_id="price",
            data_schema=self.add_suggested_values_to_schema(vol.Schema(fields), known),
            last_step=True,
        )


class _PartFlow(ConfigSubentryFlow):
    """Adds one part of the home, or changes it afterwards."""

    def _finish(self, title: str, data: dict):
        if self.source == SOURCE_RECONFIGURE:
            return self.async_update_and_abort(
                self._get_entry(), self._get_reconfigure_subentry(), title=title, data=data
            )
        return self.async_create_entry(title=title, data=data)

    async def async_step_reconfigure(self, user_input=None):
        return await self.async_step_user(user_input)

    def _known(self) -> dict:
        if self.source != SOURCE_RECONFIGURE:
            return {}
        sub = self._get_reconfigure_subentry()
        return {"name": sub.title, **sub.data}


class PanelsFlow(_PartFlow):
    async def async_step_user(self, user_input=None):
        if user_input is not None:
            return self._finish(_panel_title(user_input), user_input)
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(PANEL_FIELDS), self._known()
            ),
        )


class ApplianceFlow(_PartFlow):
    _kind = "other"
    _data: dict

    async def async_step_user(self, user_input=None):
        """The kind first, because the usual values follow from it."""
        if self.source == SOURCE_RECONFIGURE:
            self._kind = self._known()["kind"]
            return await self.async_step_details()
        if user_input is not None:
            self._kind = user_input["kind"]
            return await self.async_step_details()
        kinds = selector.SelectSelector(
            selector.SelectSelectorConfig(options=list(USUAL), mode="list", translation_key="kind")
        )
        return self.async_show_form(
            step_id="user", data_schema=vol.Schema({vol.Required("kind"): kinds}), last_step=False
        )

    async def async_step_details(self, user_input=None):
        errors = {}
        if user_input is not None:
            if ("free_from" in user_input) != ("free_until" in user_input):
                errors["base"] = "free_hours"
            elif (of := user_input.get("device")) and find_controls(self.hass, of) is None:
                errors["device"] = "cannot_start"
            else:
                self._data = {"kind": self._kind, **user_input}
                return await self.async_step_programme()
        minutes, kwh = USUAL[self._kind]
        fields = {
            vol.Required("name"): selector.TextSelector(),
            vol.Required("duration_min", default=minutes): _number(15, 720, 5, "min"),
            vol.Required("energy_kwh", default=kwh): _number(0.1, 100, 0.1, "kWh"),
            vol.Optional("earliest_start"): selector.TimeSelector(),
            vol.Optional("ready_by"): selector.TimeSelector(),
            vol.Optional("free_from"): selector.TimeSelector(),
            vol.Optional("free_until"): selector.TimeSelector(),
        }
        fields[vol.Required("delay", default=usual(self._kind))] = selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=list(BUTTONS), mode="dropdown", translation_key="delay"
            )
        )
        if others := self._can_come_after():
            fields[vol.Optional("after")] = _choice(others)
            fields[vol.Required("other_day", default=False)] = selector.BooleanSelector()
        fields[vol.Optional("per_week")] = _number(0.5, 21, 0.5, "")
        fields[vol.Optional("meter")] = selector.EntitySelector(
            selector.EntitySelectorConfig(domain="sensor", device_class="energy")
        )
        if self._machines():
            fields[vol.Optional("device")] = selector.DeviceSelector(
                selector.DeviceSelectorConfig(filter=[{"integration": of} for of in INTEGRATIONS])
            )
        if self._get_entry().data.get("phone"):
            fields[vol.Required("notify", default=False)] = selector.BooleanSelector()
        times = {"earliest_start": "07:00:00", "ready_by": "23:00:00"}
        new = times if self._kind in BY_DAY else {}
        return self.async_show_form(
            step_id="details",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(fields), user_input or self._known() or new
            ),
            errors=errors,
        )

    def _machines(self) -> bool:
        """Whether there is anything that Wattide could start. A chosen one can also be cleared."""
        devices = dr.async_get(self.hass)
        return self._known().get("device") is not None or any(
            dr.async_entries_for_config_entry(devices, entry.entry_id)
            for of in INTEGRATIONS
            for entry in self.hass.config_entries.async_entries(of)
        )

    async def async_step_programme(self, user_input=None):
        """With which programme Wattide starts it."""
        device = self._data.get("device")
        controls = find_controls(self.hass, device) if device else None
        # This way Home Assistant shows the names that the machine itself has for them.
        fields = {
            vol.Optional(of): selector.StateSelector(selector.StateSelectorConfig(entity_id=entity))
            for of in ("programme", "temperature")
            if controls and (entity := getattr(controls, of))
        }
        if user_input is not None or not fields:
            data = self._data | (user_input or {})
            return self._finish(data.pop("name"), data)
        return self.async_show_form(
            step_id="programme",
            data_schema=self.add_suggested_values_to_schema(vol.Schema(fields), self._known()),
        )

    def _can_come_after(self) -> dict[str, str]:
        """Only two can follow each other, so not a third one."""
        own = None
        if self.source == SOURCE_RECONFIGURE:
            own = self._get_reconfigure_subentry().subentry_id
        others = {
            of: sub
            for of, sub in self._get_entry().subentries.items()
            if sub.subentry_type == APPLIANCE and of != own
        }
        followed = {sub.data.get("after") for sub in others.values()}
        if own and own in followed:
            return {}
        return {
            of: sub.title
            for of, sub in others.items()
            if of not in followed and sub.data.get("after") not in others
        }
