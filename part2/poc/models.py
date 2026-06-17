"""Shared types for the proof-of-concept.

Plain dataclasses, no dependencies. The point of pinning these shapes down is
that the mock fetchers and a future live API return the *same* thing, so
swapping one for the other touches nothing downstream.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Location:
    latitude: float
    longitude: float
    label: str | None = None


@dataclass(frozen=True)
class IndicatorReading:
    """One environmental measurement at a location, with its provenance."""

    name: str
    value: float
    unit: str
    source: str
    as_of: str  # ISO date, so every reading carries when it was taken


@dataclass(frozen=True)
class Recommendation:
    intervention: str
    justification: str
    confidence: str  # "high", "moderate", or "low"
