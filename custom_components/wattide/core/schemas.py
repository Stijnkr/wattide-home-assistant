"""The two things the calculations need from `schemas.py`, without pydantic."""

from dataclasses import dataclass

SLOT = 900  # seconds; everything is planned per quarter of an hour


@dataclass(frozen=True)
class PanelArray:
    kwp: float
    tilt: float = 35
    azimuth: float = 180
