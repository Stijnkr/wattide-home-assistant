"""How long to set the delay of an appliance that has no clock, only a button for so many hours."""

from __future__ import annotations

from dataclasses import dataclass
from zoneinfo import ZoneInfo

from .core.planner import Advice, in_window

HOUR = 3600
# The delays (s) that such a button can have.
BUTTONS: dict[str, tuple[int, ...]] = {
    "none": (),
    "half_hour": tuple(i * HOUR // 2 for i in range(1, 49)),
    "hour": tuple(i * HOUR for i in range(1, 25)),
    "three_hours": (3 * HOUR, 6 * HOUR, 9 * HOUR),
}


def usual(kind: str) -> str:
    """Nearly every dishwasher has one. Of other appliances we only know when someone says so."""
    return "hour" if kind == "dishwasher" else "none"


@dataclass(frozen=True)
class Delay:
    """`wait` seconds from now, or without that: not before `possible_from`."""

    wait: int | None = None
    possible_from: int | None = None


def find_delay(advice: Advice | None, button: str, now: int, tz: ZoneInfo) -> Delay | None:
    """The delay that starts nearest to the best time, if it is set right now."""
    waits = BUTTONS[button]
    if not waits or advice is None or advice.best is None:
        return None
    first, last = advice.best.start, advice.latest_start
    if first > now + waits[-1]:
        return Delay(possible_from=first - waits[-1])
    length = advice.best.end - first

    def off(wait: int) -> int:
        """How far the start is from the times that are equally good."""
        return max(first - now - wait, now + wait - last, 0)

    # Starting without a delay is a choice too.
    allowed = [w for w in (0, *waits) if in_window(advice.load, now + w, now + w + length, tz)]
    best = min(allowed, key=off, default=None)
    if best is None or off(best) >= waits[0]:
        return None
    return Delay(wait=best)
