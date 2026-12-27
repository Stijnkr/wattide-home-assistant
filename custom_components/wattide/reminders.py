"""Tells a phone that it is time to start an appliance.

Off until someone chooses a phone, and then only for the appliances they turn it on for. The message
has a button to say that it was started.
"""

from __future__ import annotations

import logging
import time
from datetime import datetime, timedelta

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from .coordinator import WattideCoordinator
from .core.planner import LOW_SOLAR_SHARE, Advice

log = logging.getLogger(__name__)

AGAIN = 12 * 3600  # one message a day, also when the best start moves a little
PRESSED = "mobile_app_notification_action"
ACTION = "WATTIDE_STARTED_"

TEXTS = {
    "nl": {
        "title": "{name} starten",
        "start": "Beste starttijd: {start}.",
        "until": "Starten kan tot {until}.",
        "free": "De stroom hiervoor is dan gratis.",
        "cheap": "Dan is de stroom goedkoper.",
        "sun": "Naar verwachting komt {share}% van de stroom van je panelen.",
        "button": "Gestart",
        "load": "Doe hem vol en zet de bediening op afstand aan, dan start Wattide hem.",
        "began": ("{name} is gestart", "Wattide heeft het gekozen programma aangezet."),
        "failed": (
            "{name} is niet gestart",
            "Starten lukte een half uur lang niet. Kijk of de deur dicht is, of zet hem zelf aan.",
        ),
        "finished": (
            "{name} is klaar",
            "Haal hem leeg en laat de deur open staan, dan gaat het niet ruiken.",
        ),
    },
    "en": {
        "title": "Start {name}",
        "start": "Best start: {start}.",
        "until": "You can start until {until}.",
        "free": "Its power is free then.",
        "cheap": "Power is cheaper then.",
        "sun": "About {share}% of its power should come from your panels.",
        "button": "Started",
        "load": "Fill it and turn on remote control, and Wattide starts it.",
        "began": ("{name} has started", "Wattide started the programme that you chose."),
        "failed": (
            "{name} has not started",
            "Starting failed for half an hour. Check the door, or start it yourself.",
        ),
        "finished": ("{name} is done", "Empty it and leave the door open, so it stays fresh."),
    },
}


def write(advice: Advice, text: dict[str, str], tz) -> tuple[str, str]:
    best = advice.best
    parts = [text["start"].format(start=f"{datetime.fromtimestamp(best.start, tz):%H:%M}")]
    if advice.latest_start > best.start:
        until = f"{datetime.fromtimestamp(advice.latest_start, tz):%H:%M}"
        parts.append(text["until"].format(until=until))
    if best.paid_kwh < 0.005 and best.grid_kwh >= 0.05:
        parts.append(text["free"])
    elif advice.reason == "cheaper" or (
        advice.reason == "start_now" and best.solar_share < LOW_SOLAR_SHARE
    ):
        parts.append(text["cheap"])
    elif advice.reason != "before_next":
        parts.append(text["sun"].format(share=round(best.solar_share * 100)))
    return text["title"].format(name=advice.load.name), " ".join(parts)


def _texts(hass: HomeAssistant) -> dict:
    return TEXTS["nl" if hass.config.language == "nl" else "en"]


async def async_tell(
    hass: HomeAssistant, coordinator: WattideCoordinator, of: str, what: str
) -> None:
    """What Wattide did with a machine, for who wants messages about it."""
    entry = coordinator.config_entry
    phone, sub = entry.data.get("phone"), entry.subentries[of]
    if not phone or not sub.data.get("notify"):
        return
    title, message = (text.format(name=sub.title) for text in _texts(hass)[what])
    try:
        await hass.services.async_call(
            "notify",
            phone,
            {"title": title, "message": message, "data": {"tag": f"wattide-{of}"}},
            blocking=True,
        )
    except HomeAssistantError as exc:
        log.warning("A message could not be sent: %s", exc)


@callback
def async_setup(hass: HomeAssistant, coordinator: WattideCoordinator) -> None:
    entry = coordinator.config_entry
    phone = entry.data.get("phone")
    wanted = {of for of, sub in entry.subentries.items() if sub.data.get("notify")}
    if not phone or not wanted:
        return

    async def remind(_: datetime) -> None:
        now = int(time.time())
        text = _texts(hass)
        for of in wanted - coordinator.loaded:  # those start by themselves
            if not coordinator.is_time(of, now) or now - coordinator.last_told(of) < AGAIN:
                continue
            advice = coordinator.data.advice.soon[of]
            title, message = write(advice, text, dt_util.get_default_time_zone())
            if of in coordinator.starters:
                message += " " + text["load"]
            data = {
                "tag": f"wattide-{of}",
                "actions": [{"action": ACTION + of, "title": text["button"]}],
            }
            try:
                await hass.services.async_call(
                    "notify",
                    phone,
                    {"title": title, "message": message, "data": data},
                    blocking=True,
                )
            except HomeAssistantError as exc:  # tried again in a minute, while there is time
                log.warning("A reminder could not be sent: %s", exc)
                continue
            coordinator.told(of, now)

    async def pressed(event: Event) -> None:
        of = str(event.data.get("action", "")).removeprefix(ACTION)
        if of in wanted:
            await coordinator.async_started(of)

    entry.async_on_unload(async_track_time_interval(hass, remind, timedelta(minutes=1)))
    entry.async_on_unload(hass.bus.async_listen(PRESSED, pressed))
