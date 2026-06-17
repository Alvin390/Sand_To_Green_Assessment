"""Environmental indicator fetchers.

Every value here is MOCKED. The mock is deterministic: the same coordinates
always produce the same reading, derived from a hash of the location. That keeps
the demo reproducible and the tests meaningful, with no network or credentials.

The signatures are the real contract. A live version swaps the body for an API
call and returns the same IndicatorReading, so nothing downstream changes.
"""
import hashlib
from datetime import date

from models import IndicatorReading, Location


def _stable_unit_value(seed: str) -> float:
    """Hash a seed string to a stable float in [0, 1)."""
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    return int(digest[:8], 16) / 0xFFFFFFFF


def fetch_ndvi(location: Location) -> IndicatorReading:
    """Latest NDVI (vegetation greenness) for a location.

    MOCK. A live version would call the Sentinel-2 / Copernicus API, pick the
    most recent low-cloud scene over the cell, compute NDVI, and return it in
    this same shape.
    """
    raw = _stable_unit_value(f"ndvi:{location.latitude:.3f}:{location.longitude:.3f}")
    # Real NDVI runs about -0.1 (bare soil or water) to 0.9 (dense vegetation).
    ndvi = round(-0.1 + raw, 3)
    return IndicatorReading(
        name="NDVI",
        value=ndvi,
        unit="index(-1..1)",
        source="Sentinel-2 (mocked)",
        as_of=date.today().isoformat(),
    )


def fetch_rainfall(location: Location) -> IndicatorReading:
    """Cumulative rainfall over the last 30 days, in mm.

    MOCK. A live version would call NASA POWER (daily PRECTOTCORR), sum the last
    30 days for the cell, and return it in this same shape.
    """
    raw = _stable_unit_value(f"rain:{location.latitude:.3f}:{location.longitude:.3f}")
    rainfall = round(raw * 200, 1)  # spread across a plausible 0..200 mm window
    return IndicatorReading(
        name="rainfall_30d",
        value=rainfall,
        unit="mm",
        source="NASA POWER (mocked)",
        as_of=date.today().isoformat(),
    )
