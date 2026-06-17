"""Tests for the recommendation rules.

The rules are the interesting part, so that's what gets tested. Indicator
readings are constructed directly here, which is the payoff of fixing the
IndicatorReading shape: the rules can be tested without any fetcher, mock or real.
"""
from models import IndicatorReading
from recommend import (
    NDVI_HEALTHY,
    NDVI_SPARSE,
    RAIN_HIGH_MM,
    RAIN_LOW_MM,
    recommend,
)


def _ndvi(value):
    return IndicatorReading("NDVI", value, "index(-1..1)", "test", "2026-01-01")


def _rain(value):
    return IndicatorReading("rainfall_30d", value, "mm", "test", "2026-01-01")


def test_sparse_and_dry_suggests_cover_and_retention():
    recs = recommend(_ndvi(0.15), _rain(20.0))
    interventions = [r.intervention for r in recs]
    assert any("cover crops" in i.lower() for i in interventions)
    assert any("retention" in i.lower() for i in interventions)


def test_healthy_cover_suggests_maintenance():
    recs = recommend(_ndvi(0.75), _rain(80.0))
    assert "Maintain" in recs[0].intervention
    # Comfortable rainfall means no water-specific action is added.
    assert len(recs) == 1


def test_moderate_cover_suggests_rotation():
    recs = recommend(_ndvi(0.45), _rain(80.0))
    assert "rotation" in recs[0].intervention.lower()


def test_high_rainfall_flags_runoff():
    recs = recommend(_ndvi(0.75), _rain(150.0))
    assert any("runoff" in r.intervention.lower() for r in recs)


def test_every_recommendation_has_a_justification():
    recs = recommend(_ndvi(0.15), _rain(10.0))
    assert recs
    for rec in recs:
        assert rec.justification.strip()
        assert rec.confidence in {"high", "moderate", "low"}


def test_thresholds_are_ordered_sensibly():
    # Guards against an accidental edit that inverts the bands.
    assert NDVI_SPARSE < NDVI_HEALTHY
    assert RAIN_LOW_MM < RAIN_HIGH_MM
