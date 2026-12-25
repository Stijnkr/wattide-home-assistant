"""What the past year would have cost with one price and with a dynamic contract, and what a home
battery would have saved.

Plain calculations on what was measured per hour, with the rules of 2027: what is fed in is no
longer taken off what is bought.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from .core.forecast import Measured
from .core.meters import HOUR
from .core.planner import Prices
from .prices import make_prices

ENOUGH_DAYS = 28
# With less than this a summer or winter is missing, and a year says something else.
YEAR_DAYS = 300
MONTH_DAYS = 20
# A feed-in payment less its costs, for who didn't say what theirs is.
USUAL_FEED_IN = 0.05
# Energy tax of 2027 with VAT, and about 2 cents for the supplier.
USUAL_SURCHARGE = 0.13

# Usable size (kWh), and what such a battery costs with installation and VAT. The low end of the
# small ones is a model with a plug. Asked around in December 2026.
BATTERIES = ((2.5, 800, 2300), (5.0, 2000, 5500), (10.0, 5500, 8500), (15.0, 7500, 11000))
# Makers usually promise this long.
LIFE_YEARS = 10
# What comes out of a battery of what went in, conversion included.
EFFICIENCY = 0.9
# It charges and discharges in at least two hours.
LEVELS, MOST_LEVELS = 10, 5


@dataclass(frozen=True)
class Hour:
    ts: int
    bought: float  # kWh
    returned: float
    buy: float  # EUR per kWh
    sell: float

    @property
    def cost(self) -> float:
        return self.bought * self.buy - self.returned * self.sell


def with_prices(used: Mapping[int, Measured], prices: Prices) -> list[Hour]:
    """`used` has the average of a quarter for each hour, as `readings.py` gives it."""
    return [
        Hour(ts, m.import_wh * 4 / 1000, m.export_wh * 4 / 1000, *prices[ts])
        for ts, m in sorted(used.items())
    ]


def own_use_only(hours: Sequence[Hour], size: float) -> float:
    """The cost with a battery that keeps what is left over and gives it back when it is short.

    It discharges first, so within an hour it can't use power that may only have come later."""
    most = size * MOST_LEVELS / LEVELS
    stored = cost = 0.0
    for h in hours:
        out = min(h.bought, stored, most)
        stored -= out
        into = min(h.returned, most, (size - stored) / EFFICIENCY)
        stored += into * EFFICIENCY
        cost += (h.bought - out) * h.buy - (h.returned - into) * h.sell
    return cost


def best_use(hours: Sequence[Hour], size: float) -> float:
    """The least cost with a battery that also trades: it knows all prices and all use ahead.

    From the last hour back, for each level of the battery, the best that can still follow. A real
    battery has to guess the use and the sun, so it does worse than this."""
    step = size / LEVELS
    follows = [0.0] * (LEVELS + 1)
    for h in reversed(hours):
        moves = []
        for change in range(-MOST_LEVELS, MOST_LEVELS + 1):
            if change > 0:
                need = change * step / EFFICIENCY
                sun = min(need, h.returned)
                extra = (need - sun) * h.buy + sun * h.sell
            else:
                give = -change * step
                own = min(give, h.bought)
                extra = -own * h.buy - (give - own) * h.sell
            moves.append((change, extra))
        follows = [
            h.cost
            + min(
                extra + follows[level + change]
                for change, extra in moves
                if 0 <= level + change <= LEVELS
            )
            for level in range(LEVELS + 1)
        ]
    return follows[0]


def verdict(saves: float, low: float, high: float) -> str:
    """Whether a battery earns itself back in its life."""
    worth = saves * LIFE_YEARS
    return "no" if worth < low else "yes" if worth >= high else "maybe"


def compare(
    used: Mapping[int, Measured],
    market: Mapping[int, float],
    contract: Mapping,
    tz: ZoneInfo,
    has_battery: bool,
) -> dict | None:
    """None while there are too few days with both readings and prices."""
    used = {ts: m for ts, m in used.items() if ts in market}
    days = len(used) / 24
    if days < ENOUGH_DAYS:
        return None
    times = sorted(used)
    is_dynamic = contract.get("contract") == "dynamic"
    terms = {
        "contract": "dynamic",
        "surcharge": contract.get("surcharge", USUAL_SURCHARGE),
        "feed_in_cost": contract.get("feed_in_cost", 0.0),
    }
    dynamic = with_prices(used, make_prices(terms, times, market, tz))
    feed_in = contract.get("feed_in", USUAL_FEED_IN)
    own = None
    if not is_dynamic and "price" in contract:
        own = with_prices(used, make_prices({**contract, "feed_in": feed_in}, times, {}, tz))

    bought, returned = (sum(getattr(h, of) for h in dynamic) for of in ("bought", "returned"))
    total = sum(h.cost for h in dynamic)
    months: dict[str, dict] = {}
    for of, series in (("dynamic", dynamic), ("own", own or [])):
        for h in series:
            month = months.setdefault(f"{datetime.fromtimestamp(h.ts, tz):%Y-%m}", {"hours": 0})
            month[of] = month.get(of, 0.0) + h.cost
            month["hours"] += of == "dynamic"

    result = {
        "days": round(days),
        "from": times[0],
        "until": times[-1] + HOUR,
        "whole_year": days >= YEAR_DAYS,
        "bought": round(bought, 1),
        "returned": round(returned, 1),
        "contract": contract.get("contract", "fixed"),
        "own": own and round(sum(h.cost for h in own), 2),
        "dynamic": round(total, 2),
        "surcharge": terms["surcharge"],
        "feed_in": feed_in,
        "feed_in_assumed": "feed_in" not in contract,
        # With one price below this, that is the cheaper contract.
        "even_price": round((total + returned * feed_in) / bought, 4) if bought else None,
        "months": [
            {"month": m, **{of: round(v, 2) for of, v in costs.items() if of != "hours"}}
            for m, costs in sorted(months.items())
            if costs["hours"] >= MONTH_DAYS * 24  # a few days next to whole months mislead
        ],
        "life_years": LIFE_YEARS,
        "batteries": None,
    }
    if days >= YEAR_DAYS and not has_battery:
        yearly = 365 / days
        result["batteries"] = []
        for size, low, high in BATTERIES:
            row = {"size": size, "low": low, "high": high}
            for of, series, cost in (
                ("own", own, own_use_only),
                ("dynamic", dynamic, best_use),
            ):
                if series:
                    saves = (sum(h.cost for h in series) - cost(series, size)) * yearly
                    row[of] = {"saves": round(saves), "verdict": verdict(saves, low, high)}
            result["batteries"].append(row)
    return result
