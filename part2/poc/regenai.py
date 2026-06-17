"""RegenAI proof-of-concept.

Takes a location, "fetches" two environmental indicators (NDVI and rainfall),
and prints a short set of regenerative interventions with justifications.

The data is mocked (see indicators.py). The structure mirrors the real design:
resolve the location, fetch indicators, run the rules, format the output. Each
stage is its own module so a real data source slots in without disturbing the
rest.

Run it:
    python regenai.py --region Nairobi
    python regenai.py --lat -1.29 --lon 36.82
"""
import argparse

from indicators import fetch_ndvi, fetch_rainfall
from models import Location
from recommend import recommend

# A stand-in for a geocoder so region names work in the demo. A real version
# would call a geocoding API and resolve to a bounding box, not a single point.
_REGION_GAZETTEER = {
    "nairobi": (-1.29, 36.82),
    "marrakech": (31.63, -7.99),
    "sahel": (15.00, 0.00),
    "cordoba": (37.89, -4.78),
}


def resolve_location(args: argparse.Namespace) -> Location:
    if args.region:
        key = args.region.strip().lower()
        if key not in _REGION_GAZETTEER:
            known = ", ".join(sorted(_REGION_GAZETTEER))
            raise SystemExit(
                f"Unknown region '{args.region}'. Known regions in this mock "
                f"gazetteer: {known}."
            )
        lat, lon = _REGION_GAZETTEER[key]
        return Location(lat, lon, label=args.region.strip().title())

    if args.lat is None or args.lon is None:
        raise SystemExit("Provide either --region NAME or both --lat and --lon.")
    if not -90 <= args.lat <= 90 or not -180 <= args.lon <= 180:
        raise SystemExit("Latitude must be -90..90 and longitude -180..180.")
    return Location(args.lat, args.lon)


def format_report(location, ndvi, rainfall, recommendations) -> str:
    label = location.label or f"{location.latitude}, {location.longitude}"
    lines = [
        f"Location: {label}  ({location.latitude}, {location.longitude})",
        "",
        "Indicators",
    ]
    for reading in (ndvi, rainfall):
        lines.append(
            f"  - {reading.name}: {reading.value} {reading.unit}  "
            f"[{reading.source}, as of {reading.as_of}]"
        )
    lines += ["", "Recommended interventions"]
    for i, rec in enumerate(recommendations, start=1):
        lines.append(f"  {i}. {rec.intervention}  (confidence: {rec.confidence})")
        lines.append(f"     {rec.justification}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "RegenAI proof-of-concept: a location goes in, regenerative "
            "recommendations come out. Indicator data is mocked."
        )
    )
    parser.add_argument("--region", help="A known region name, e.g. Nairobi")
    parser.add_argument("--lat", type=float, help="Latitude (use with --lon)")
    parser.add_argument("--lon", type=float, help="Longitude (use with --lat)")
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    location = resolve_location(args)
    ndvi = fetch_ndvi(location)
    rainfall = fetch_rainfall(location)
    recommendations = recommend(ndvi, rainfall)
    print(format_report(location, ndvi, rainfall, recommendations))


if __name__ == "__main__":
    main()
