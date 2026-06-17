"""The recommendation rules.

This is the deterministic guardrail layer from the design write-up, in miniature.
Indicator values map to interventions through readable thresholds. The thresholds
encode agronomic assumptions, so they sit here in the open, named and commented,
rather than buried as magic numbers. They're sensible starting points, not
settled science, and a real system would tune them per region.
"""
from models import IndicatorReading, Recommendation

# Vegetation cover, read from NDVI.
NDVI_SPARSE = 0.3   # below this, ground cover is thin and soil is exposed
NDVI_HEALTHY = 0.6  # at or above this, cover is in good shape

# Moisture, read from 30-day rainfall (mm).
RAIN_LOW_MM = 40.0    # below this, the site is moisture-stressed
RAIN_HIGH_MM = 120.0  # above this, runoff and erosion become the concern


def recommend(
    ndvi: IndicatorReading, rainfall: IndicatorReading
) -> list[Recommendation]:
    """Turn two indicator readings into a short, justified intervention list."""
    recommendations: list[Recommendation] = []

    recommendations.append(_vegetation_rule(ndvi, rainfall))

    water_rule = _water_rule(rainfall)
    if water_rule is not None:
        recommendations.append(water_rule)

    return recommendations


def _vegetation_rule(
    ndvi: IndicatorReading, rainfall: IndicatorReading
) -> Recommendation:
    if ndvi.value < NDVI_SPARSE:
        # Sparse cover is the clearest signal; confidence dips if it's also dry,
        # since establishing cover crops is harder under moisture stress.
        confidence = "high" if rainfall.value >= RAIN_LOW_MM else "moderate"
        return Recommendation(
            intervention="Establish cover crops",
            justification=(
                f"NDVI is {ndvi.value}, below {NDVI_SPARSE}, so ground cover is "
                "sparse and soil is exposed. Cover crops protect and rebuild it."
            ),
            confidence=confidence,
        )
    if ndvi.value >= NDVI_HEALTHY:
        return Recommendation(
            intervention="Maintain with rotational grazing or low-till",
            justification=(
                f"NDVI is {ndvi.value}, at or above {NDVI_HEALTHY}, so cover is "
                "healthy. Keep it that way with low-disturbance practices."
            ),
            confidence="high",
        )
    return Recommendation(
        intervention="Introduce diverse crop rotation",
        justification=(
            f"NDVI is {ndvi.value}, between {NDVI_SPARSE} and {NDVI_HEALTHY}: "
            "moderate cover with room to improve. Rotation builds organic matter "
            "and resilience."
        ),
        confidence="moderate",
    )


def _water_rule(rainfall: IndicatorReading) -> Recommendation | None:
    if rainfall.value < RAIN_LOW_MM:
        return Recommendation(
            intervention="Add water-retention measures (mulching, swales)",
            justification=(
                f"Rainfall is {rainfall.value} mm over 30 days, below "
                f"{RAIN_LOW_MM}, so the site is moisture-stressed. Retention "
                "keeps what little falls in the soil."
            ),
            confidence="high",
        )
    if rainfall.value > RAIN_HIGH_MM:
        return Recommendation(
            intervention="Manage runoff with contour planting or buffer strips",
            justification=(
                f"Rainfall is {rainfall.value} mm over 30 days, above "
                f"{RAIN_HIGH_MM}, so erosion and runoff are the risk. Contour "
                "features slow water down."
            ),
            confidence="moderate",
        )
    # Comfortable moisture range: no water-specific action needed.
    return None
