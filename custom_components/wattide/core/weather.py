"""Irradiance and temperature from Open-Meteo, cached in memory."""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

import httpx

from .forecast import Weather
from .schemas import SLOT, PanelArray

log = logging.getLogger(__name__)

ATTRIBUTION = "Weather data by Open-Meteo.com (CC BY 4.0)"
PAST_DAYS = 14
FORECAST_DAYS = 4

REFRESH_AFTER = 3600
RETRY_AFTER = 300
# A forecast that could not be refreshed stays usable for this long.
USABLE_FOR = 24 * 3600


class WeatherUnavailable(Exception):
    pass


@dataclass
class _Entry:
    lock: threading.Lock = field(default_factory=threading.Lock)
    fetched: float = 0.0
    retry_at: float = 0.0
    used: float = 0.0
    series: dict | None = None


def parse(payload: dict) -> dict[int, Weather]:
    try:
        data = payload["minutely_15"]
        rows = zip(
            data["time"], data["global_tilted_irradiance"], data["temperature_2m"], strict=True
        )
        # Open-Meteo labels an average with the end of its quarter; Wattide uses the start.
        return {
            int(ts) - SLOT: Weather(max(float(sun), 0.0), 15.0 if temp is None else float(temp))
            for ts, sun, temp in rows
            if sun is not None
        }
    except (KeyError, TypeError, ValueError) as exc:
        raise WeatherUnavailable("unexpected answer") from exc


def parse_places(payload: dict) -> list[dict]:
    try:
        places = []
        for found in payload.get("results") or []:
            parts = [found["name"], found.get("admin1"), found.get("country")]
            places.append(
                {
                    "label": ", ".join(dict.fromkeys(p for p in parts if p))[:100],
                    "latitude": float(found["latitude"]),
                    "longitude": float(found["longitude"]),
                }
            )
        return places
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise WeatherUnavailable("unexpected answer") from exc


def _nearby(latitude: float, longitude: float) -> tuple[float, float]:
    # Two decimals is about a kilometre: enough for the weather, without telling the
    # weather service where someone lives. Neighbours also share one request.
    return round(latitude, 2), round(longitude, 2)


class WeatherService:
    def __init__(
        self,
        url: str,
        places_url: str = "",
        transport: httpx.BaseTransport | None = None,
        past_url: str = "",
    ) -> None:
        self._past_url = past_url
        self._url = url
        self._places_url = places_url
        self._client = httpx.Client(timeout=15, transport=transport)
        self._entries: dict[tuple, _Entry] = {}
        self._lock = threading.Lock()

    def close(self) -> None:
        self._client.close()

    def places(self, name: str) -> list[dict]:
        try:
            response = self._client.get(
                self._places_url, params={"name": name, "count": 8, "language": "nl"}
            )
            response.raise_for_status()
            return parse_places(response.json())
        except (httpx.HTTPError, ValueError) as exc:
            log.warning("Place search failed: %s", exc.__class__.__name__)
            raise WeatherUnavailable("place search failed") from exc

    def get(self, latitude: float, longitude: float, panel: PanelArray) -> dict[int, Weather]:
        """Sun and temperature per quarter for one group of panels."""
        key = (*_nearby(latitude, longitude), panel.tilt, panel.azimuth)
        return self._remembered(key, lambda: self._fetch(*key))

    def temperatures(self, latitude: float, longitude: float) -> dict[int, float]:
        """Outdoor temperature (°C) per hour, of the past two weeks and the coming days."""
        place = _nearby(latitude, longitude)
        days = {"past_days": PAST_DAYS, "forecast_days": FORECAST_DAYS}
        return self._remembered(
            (*place, "temperature"), lambda: self._temperatures(self._url, place, days)
        )

    def past_temperatures(self, latitude: float, longitude: float, days: int) -> dict[int, float]:
        """Outdoor temperature (°C) per hour since `days` ago, as it really was."""
        place = _nearby(latitude, longitude)
        today = datetime.now(UTC).date()
        dates = {
            "start_date": (today - timedelta(days=days)).isoformat(),
            "end_date": today.isoformat(),
        }
        archive = self._remembered(
            (*place, days, "past"), lambda: self._temperatures(self._past_url, place, dates)
        )
        # The archive runs a few days behind.
        return self.temperatures(latitude, longitude) | archive

    def day_ahead(
        self, url: str, latitude: float, longitude: float, days: int, panel: PanelArray | None
    ) -> tuple[dict[int, float], dict[int, float]]:
        """Per hour since `days` ago what was forecast 24 hours before it, and what the latest
        forecast said. Sun on a group of panels (W/m²), or without panels the temperature."""
        place = _nearby(latitude, longitude)
        name = "global_tilted_irradiance" if panel else "temperature_2m"
        today = datetime.now(UTC).date()
        params = {
            "latitude": place[0],
            "longitude": place[1],
            "hourly": f"{name},{name}_previous_day1",
            "start_date": (today - timedelta(days=days)).isoformat(),
            "end_date": today.isoformat(),
            "timeformat": "unixtime",
            "timezone": "UTC",
        }
        if panel:
            params |= {"tilt": panel.tilt, "azimuth": panel.azimuth - 180}
        # The average of an hour is labelled with its end.
        shift = 3600 if panel else 0
        try:
            response = self._client.get(url, params=params, timeout=60)
            response.raise_for_status()
            data = response.json()["hourly"]
            before, latest = (
                {
                    int(ts) - shift: float(value)
                    for ts, value in zip(data["time"], data[key], strict=True)
                    if value is not None
                }
                for key in (f"{name}_previous_day1", name)
            )
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
            # Not the exception text: it contains the address with the location.
            raise WeatherUnavailable(f"no past forecasts: {exc.__class__.__name__}") from exc
        return before, latest

    def _remembered(self, key: tuple, fetch: Callable[[], dict]) -> dict:
        now = time.time()
        with self._lock:
            self._entries = {
                k: e for k, e in self._entries.items() if now - e.used < USABLE_FOR or k == key
            }
            entry = self._entries.setdefault(key, _Entry())
            entry.used = now
        with entry.lock:
            fresh = entry.series is not None and now - entry.fetched < REFRESH_AFTER
            if not fresh and now >= entry.retry_at:
                try:
                    entry.series = fetch()
                    entry.fetched = now
                except (httpx.HTTPError, ValueError, WeatherUnavailable) as exc:
                    # Not the exception text: it contains the address with the location.
                    log.warning("Weather forecast failed: %s", exc.__class__.__name__)
                    entry.retry_at = now + RETRY_AFTER
            if entry.series is None or now - entry.fetched > USABLE_FOR:
                raise WeatherUnavailable("no forecast")
            return entry.series

    def _temperatures(self, url: str, place: tuple[float, float], days: dict) -> dict[int, float]:
        response = self._client.get(
            url,
            params={
                "latitude": place[0],
                "longitude": place[1],
                "hourly": "temperature_2m",
                "timeformat": "unixtime",
                "timezone": "UTC",
                **days,
            },
        )
        response.raise_for_status()
        try:
            data = response.json()["hourly"]
            rows = zip(data["time"], data["temperature_2m"], strict=True)
            return {int(ts): float(t) for ts, t in rows if t is not None}
        except (KeyError, TypeError) as exc:
            raise WeatherUnavailable("unexpected answer") from exc

    def _fetch(self, latitude: float, longitude: float, tilt: float, azimuth: float) -> dict:
        response = self._client.get(
            self._url,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "tilt": tilt,
                "azimuth": azimuth - 180,  # Open-Meteo: 0 = south, -90 = east
                "minutely_15": "global_tilted_irradiance,temperature_2m",
                "past_days": PAST_DAYS,
                "forecast_days": FORECAST_DAYS,
                "timeformat": "unixtime",
                "timezone": "UTC",
            },
        )
        response.raise_for_status()
        return parse(response.json())
