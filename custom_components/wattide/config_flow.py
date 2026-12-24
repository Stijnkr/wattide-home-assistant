"""The questions on the screen of Home Assistant."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.config_entries import (
    SOURCE_RECONFIGURE,
    ConfigFlow,
    ConfigSubentryFlow,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector

from .const import APPLIANCE, DEVICES, DOMAIN, PANELS
from .core.meters import BridgeRefused, find_sources, list_devices
from .readings import async_preferences

KINDS = ["washing_machine", "dryer", "dishwasher", "other"]
PHONE = "mobile_app_"


def _number(low: float, high: float, step: float, unit: str) -> selector.NumberSelector:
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
    vol.Required("kwp"): _number(0.1, 1000, 0.01, "kWp"),
    vol.Required("tilt", default=35): _number(0, 90, 1, "°"),
    vol.Required("azimuth", default=180): _number(0, 360, 1, "°"),
}


def _panel_title(data: dict) -> str:
    return f"{data['kwp']:g} kWp, {data['azimuth']:g}°"


async def _home_fields(hass: HomeAssistant, prefs) -> dict:
    fields: dict = {vol.Optional("inverter_max_w"): _number(1, 1_000_000, 1, "W")}
    if devices := list_devices(prefs):
        fields |= {vol.Optional(kind): _choice(devices) for kind in DEVICES}
    phones = {
        name: name.removeprefix(PHONE).replace("_", " ").capitalize()
        for name in sorted(hass.services.async_services_for_domain("notify"))
        if name.startswith(PHONE)
    }
    if phones:
        fields[vol.Optional("phone")] = _choice(phones)
    return fields


def _same_meter(data: dict) -> bool:
    chosen = [data[kind] for kind in DEVICES if data.get(kind)]
    return len(chosen) != len(set(chosen))


class WattideFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @classmethod
    @callback
    def async_get_supported_subentry_types(cls, config_entry) -> dict:
        return {APPLIANCE: ApplianceFlow, PANELS: PanelsFlow}

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        prefs = await async_preferences(self.hass)
        try:
            find_sources(prefs)
        except BridgeRefused as exc:
            return self.async_abort(reason=exc.code)
        errors = {}
        if user_input is not None:
            if not _same_meter(user_input):
                names = {str(key) for key in PANEL_FIELDS}
                panels = {k: v for k, v in user_input.items() if k in names}
                return self.async_create_entry(
                    title="Wattide",
                    data={k: v for k, v in user_input.items() if k not in names},
                    subentries=[
                        {
                            "subentry_type": PANELS,
                            "data": panels,
                            "title": _panel_title(panels),
                            "unique_id": None,
                        }
                    ],
                )
            errors["base"] = "same_meter"
        schema = vol.Schema(PANEL_FIELDS | await _home_fields(self.hass, prefs))
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )

    async def async_step_reconfigure(self, user_input=None):
        entry = self._get_reconfigure_entry()
        errors = {}
        if user_input is not None:
            if not _same_meter(user_input):
                return self.async_update_and_abort(entry, data=user_input)
            errors["base"] = "same_meter"
        prefs = await async_preferences(self.hass)
        schema = vol.Schema(await _home_fields(self.hass, prefs))
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(schema, user_input or entry.data),
            errors=errors,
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
    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            if ("free_from" in user_input) != ("free_until" in user_input):
                errors["base"] = "free_hours"
            else:
                data = dict(user_input)
                return self._finish(data.pop("name"), data)
        fields = {
            vol.Required("name"): selector.TextSelector(),
            vol.Required("kind"): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=KINDS, mode="dropdown", translation_key="kind"
                )
            ),
            vol.Required("duration_min", default=120): _number(15, 720, 5, "min"),
            vol.Required("energy_kwh", default=1.0): _number(0.1, 50, 0.1, "kWh"),
            vol.Optional("earliest_start"): selector.TimeSelector(),
            vol.Optional("ready_by"): selector.TimeSelector(),
            vol.Optional("free_from"): selector.TimeSelector(),
            vol.Optional("free_until"): selector.TimeSelector(),
        }
        if others := self._can_come_after():
            fields[vol.Optional("after")] = _choice(others)
        if self._get_entry().data.get("phone"):
            fields[vol.Required("notify", default=False)] = selector.BooleanSelector()
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(fields), user_input or self._known()
            ),
            errors=errors,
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
