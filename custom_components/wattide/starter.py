"""When a loaded machine starts. Plain decisions, without Home Assistant.

Turning on remote control at the machine is how someone says that the laundry is in and that Wattide
may start it, once. So each turn needs that button again: a machine that keeps remote control on
after its programme still holds the clean laundry, or nothing. Turning it off, or starting by hand,
always wins.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

# How long after a failed start it is tried again, and for how long.
RETRY = 5 * 60
GIVE_UP = 30 * 60
# A machine may turn remote control off and on again around the end of its programme.
SETTLE = 5 * 60
# Someone who pauses a programme, for a forgotten sock, goes on within this time.
PAUSE = 3 * 60


class Step(Enum):
    LOADED = "loaded"
    UNLOADED = "unloaded"
    START = "start"
    BEGAN = "began"  # started by Wattide
    BEGAN_BY_HAND = "began_by_hand"
    FAILED = "failed"
    FINISHED = "finished"


@dataclass
class Starter:
    """What is remembered about one machine."""

    remote: bool | None = None
    running: bool = False
    loaded: bool = False
    due: int = 0  # the moment it had to start
    tried: int = 0
    ended: int = 0
    ending: bool = False  # it stopped, but may only be paused

    def look(
        self, now: int, remote: bool | None, running: bool | None, best: int | None
    ) -> Step | None:
        """What to do now. `remote` and `running` are None when the machine can't be reached,
        `best` is the start that the forecast found."""
        if running:
            began, self.running = not self.running and not self.ending, True
            self.ending = False
            if remote is not None:
                self.remote = remote
            ours = self.due and self.tried
            self._forget()
            return (Step.BEGAN if ours else Step.BEGAN_BY_HAND) if began else None
        if self.running and running is not None:
            self.running, self.ended, self.ending = False, now, True
        if remote is not None and running is not None:
            before, self.remote = self.remote, remote
            if not remote and self.loaded:
                self._forget()
                return Step.UNLOADED
            # Without knowing how it was before, nobody knows whether this was for a new load.
            if remote and before is False and now - self.ended >= SETTLE:
                self.loaded = True
                return Step.LOADED
            if self.ending and now - self.ended >= PAUSE:
                self.ending = False
                return Step.FINISHED
        if not self.loaded:
            return None
        if not self.due and best is not None and best <= now:
            self.due = now
        if not self.due:
            return None
        if now - self.due >= GIVE_UP:
            self._forget()
            return Step.FAILED
        if remote and now - self.tried >= RETRY:
            self.tried = now
            return Step.START
        return None

    def _forget(self) -> None:
        self.loaded, self.due, self.tried = False, 0, 0
