# RegenAI proof-of-concept

A small, runnable slice of the RegenAI idea: give it a location, it "fetches"
two environmental indicators and returns a short list of regenerative
interventions, each with a justification you can trace back to the numbers.

This is the companion to the design write-up. It exists to show how the pieces
fit together in code, not to be a working product.

## What it does

1. Resolves a location, either a region name or raw coordinates.
2. Fetches two indicators: NDVI (vegetation greenness) and 30-day rainfall.
3. Runs a small rules engine to pick interventions.
4. Prints a readable report with the evidence behind each recommendation.

The indicator data is **mocked**, and clearly labelled as such in
`indicators.py`. The mock is deterministic, derived from the coordinates, so the
same location always gives the same answer and the tests mean something. The
fetcher signatures are the real contract: a live version swaps the function body
for an API call (Sentinel-2 for NDVI, NASA POWER for rainfall) and returns the
same `IndicatorReading`, so nothing downstream changes.

## Running it

Needs only Python 3.10+ (standard library, no install). From this directory:

```bash
python regenai.py --region Nairobi
python regenai.py --lat -1.29 --lon 36.82
```

Known region names in the mock gazetteer: Nairobi, Marrakech, Sahel, Cordoba.

Sample output:

```
Location: Nairobi  (-1.29, 36.82)

Indicators
  - NDVI: 0.249 index(-1..1)  [Sentinel-2 (mocked), as of 2026-06-18]
  - rainfall_30d: 4.7 mm  [NASA POWER (mocked), as of 2026-06-18]

Recommended interventions
  1. Establish cover crops  (confidence: moderate)
     NDVI is 0.249, below 0.3, so ground cover is sparse and soil is exposed. Cover crops protect and rebuild it.
  2. Add water-retention measures (mulching, swales)  (confidence: high)
     Rainfall is 4.7 mm over 30 days, below 40.0, so the site is moisture-stressed. Retention keeps what little falls in the soil.
```

(The `as_of` date is today's, and the exact values depend on the coordinates, since the mock derives them from the location.)

## Running the tests

The tests cover the rules, which are the part worth testing. With pytest:

```bash
python -m pytest
```

## What I'd build next

In rough priority order:

- **Replace the mocks with real calls.** NASA POWER first, since it needs no
  auth, then Sentinel-2 for NDVI. The `IndicatorReading` shape stays put.
- **Add a normalization step** between fetch and rules, once real sources bring
  their mismatched units, resolutions, and timestamps.
- **Move the rules behind the hybrid layer** from the design doc: keep these
  deterministic rules as the guardrail, add an LLM to synthesize and explain,
  and require every recommendation to cite the values behind it.
- **Carry confidence and data-quality through** to the output, so stale or
  cloud-obscured reads visibly lower confidence rather than passing silently.
