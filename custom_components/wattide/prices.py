"""What power costs per quarter of an hour, for the contract of this home.

Prices of the Dutch power exchange need no account and no other integration. They are known until
midnight, and from about one o'clock in the afternoon also for the next day. What is not known yet
is estimated from the same hours in the past week.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime, time, timedelta
from statistics import mean
from zoneinfo import ZoneInfo

import httpx

from .core.measurements import midnight
from .core.meters import HOUR
from .core.planner import Prices
from .core.schemas import SLOT

log = logging.getLogger(__name__)

VAT = 1.21
PAST_DAYS = 7
PUBLISHED = 13  # o'clock
MOST_DAYS = 28  # that a source gives at once
# In the Netherlands the low rate also counts all weekend.
LOW_FROM, LOW_UNTIL = "23:00:00", "07:00:00"


class Market:
    """Prices of the exchange (EUR per kWh, without tax), remembered until there can be new ones."""

    def __init__(self, transport: httpx.BaseTransport | None = None) -> None:
        self._client = httpx.Client(timeout=15, transport=transport)
        self._known: dict[int, float] = {}

    def close(self) -> None:
        self._client.close()

    def get(self, tz: ZoneInfo, now: int) -> dict[int, float]:
        local = datetime.fromtimestamp(now, tz)
        ahead = 2 if local.hour >= PUBLISHED else 1
        until = midnight(local.date() + timedelta(days=ahead), tz)
        if until - SLOT not in self._known:
            first = local.date() - timedelta(days=PAST_DAYS)
            last = local.date() + timedelta(days=1)
            for source in (self._energy_charts, self._energy_zero):
                try:
                    found = source(first, last, tz)
                except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
                    log.info("No prices from %s: %s", source.__name__, type(exc).__name__)
                    continue
                self._known = {
                    ts: price
                    for ts, price in (self._known | found).items()
                    if ts >= midnight(first, tz)
                }
                if until - SLOT in self._known:
                    break
        return self._known

    def past(self, first: date, last: date, tz: ZoneInfo) -> dict[int, float]:
        """The average price per hour of whole days, or what could be found of them."""
        best: dict[int, float] = {}
        for source in (self._energy_charts, self._energy_zero):
            found: dict[int, float] = {}
            try:
                day = first
                while day <= last:
                    until = min(day + timedelta(days=MOST_DAYS - 1), last)
                    found |= source(day, until, tz)
                    day = until + timedelta(days=1)
            except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
                log.info("No past prices from %s: %s", source.__name__, type(exc).__name__)
            if len(found) > len(best):
                best = found
            if midnight(last, tz) in found:
                break
        by_hour = defaultdict(list)
        for ts, price in best.items():
            by_hour[ts // HOUR * HOUR].append(price)
        return {ts: round(mean(p), 6) for ts, p in sorted(by_hour.items())}

    def _ask(self, url: str, params: dict) -> dict:
        answer = self._client.get(url, params=params)
        answer.raise_for_status()
        return answer.json()

    def _energy_charts(self, first: date, last: date, tz: ZoneInfo) -> dict[int, float]:
        found = self._ask(
            "https://api.energy-charts.info/price",
            {"bzn": "NL", "start": first.isoformat(), "end": last.isoformat()},
        )
        rows = zip(found["unix_seconds"], found["price"], strict=True)
        return _per_quarter({int(ts): p / 1000 for ts, p in rows if p is not None})

    def _energy_zero(self, first: date, last: date, tz: ZoneInfo) -> dict[int, float]:
        def moment(day: date) -> str:
            at = datetime.fromtimestamp(midnight(day, tz), UTC)
            return f"{at:%Y-%m-%dT%H:%M:%S}.000Z"

        found = self._ask(
            "https://api.energyzero.nl/v1/energyprices",
            {
                "fromDate": moment(first),
                "tillDate": moment(last + timedelta(days=1)),
                "interval": 4,  # per hour
                "usageType": 1,  # power
                "inclBtw": "false",
            },
        )
        return _per_quarter(
            {
                int(datetime.fromisoformat(row["readingDate"]).timestamp()): float(row["price"])
                for row in found["Prices"]
            }
        )


def _per_quarter(prices: Mapping[int, float]) -> dict[int, float]:
    """The exchange has a price per quarter, but some give only the average of the hour."""
    times = sorted(prices)
    if len(times) < 2:
        return {}
    step = min(b - a for a, b in zip(times, times[1:], strict=False))
    return {t: prices[ts] for ts in times for t in range(ts, ts + step, SLOT)}


def expected_market(
    slots: Sequence[int], known: Mapping[int, float], tz: ZoneInfo
) -> dict[int, float] | None:
    by_hour = defaultdict(list)
    for ts, price in known.items():
        by_hour[datetime.fromtimestamp(ts, tz).hour].append(price)
    if len(by_hour) < 24:
        return None
    usual = {hour: mean(prices) for hour, prices in by_hour.items()}
    return {ts: known.get(ts, usual[datetime.fromtimestamp(ts, tz).hour]) for ts in slots}


def make_prices(
    contract: Mapping, slots: Sequence[int], known: Mapping[int, float], tz: ZoneInfo
) -> Prices | None:
    """What a kWh costs and what feeding one in brings, or None when that is not known."""
    kind = contract.get("contract")
    if kind == "dynamic":
        market = expected_market(slots, known, tz)
        extra, fee = contract["surcharge"], contract.get("feed_in_cost", 0.0)
        return market and {ts: (p * VAT + extra, p - fee) for ts, p in market.items()}
    if "price" not in contract:
        return None
    normal, sell = contract["price"], contract.get("feed_in", 0.0)
    if kind != "day_night":
        return dict.fromkeys(slots, (normal, sell))
    since, until = (
        time.fromisoformat(contract.get(key, usual))
        for key, usual in (("low_from", LOW_FROM), ("low_until", LOW_UNTIL))
    )

    def low(ts: int) -> bool:
        at = datetime.fromtimestamp(ts, tz)
        clock = at.time()
        inside = since <= clock < until if since < until else clock >= since or clock < until
        return inside or at.weekday() >= 5

    return {ts: (contract["price_low"] if low(ts) else normal, sell) for ts in slots}
