# Phase 5 - RegenAI proof-of-concept

The second Part 2 deliverable. A small, runnable script that demonstrates one slice of the RegenAI idea end to end. The brief says mocked data is completely fine and that they're looking at structure and reasoning, not a working product. So the bar is: clean code, clearly labelled mocks, and function signatures that could be wired to the real thing without a rewrite.

Lives in `part2/poc/`.

## What it does

Take a location (lat/lon, or a region name that resolves to a coordinate), "fetch" two environmental indicators - NDVI for vegetation and recent rainfall - and return a small set of recommended interventions, each with a one-line justification tied to the numbers.

## Structure

```
part2/poc/
|-- regenai.py        entry point, CLI
|-- indicators.py     the (mocked) data fetchers
|-- recommend.py      the rules that turn indicators into interventions
|-- models.py         dataclasses for the shared types
|-- test_recommend.py a couple of tests on the recommendation logic
|-- README.md
```

The split mirrors the real architecture from the design doc: fetching is separate from reasoning, so swapping a mock for a live API touches one file.

## The mock boundary

This is the bit that shows intent. Each fetcher has the signature it would have against a real source:

```python
def fetch_ndvi(location: Location) -> IndicatorReading:
    """Return the latest NDVI for a location.

    MOCK: values are synthesized from the coordinates so the demo is
    deterministic. A live version would call the Sentinel-2 / Copernicus
    API here and parse the response into the same IndicatorReading.
    """
```

`IndicatorReading` carries the value, units, a timestamp, and the source name, so the shape doesn't change when the data goes real. The mocks are deterministic (derived from the inputs) so the same location always gives the same answer, which makes the tests meaningful.

## The recommendation logic

A small rules engine, the deterministic layer from the design doc in miniature. Indicator values map to interventions through readable thresholds, for example:

- Low NDVI plus low rainfall -> cover cropping and water-retention measures, justified by sparse vegetation and moisture stress
- Healthy NDVI -> maintenance practices like rotational grazing or minimal till
- Moderate cases get the in-between set

Each returned recommendation includes the intervention, a justification that names the indicator and value behind it, and a confidence note. The thresholds are constants with comments explaining the why, so the agronomic assumptions are visible and arguable rather than buried.

## Interface

A small CLI via argparse:

```
python regenai.py --lat -1.29 --lon 36.82
python regenai.py --region "Marrakech"
```

Output is readable plain text: the resolved location, the indicator readings with their sources, then the recommendations with justifications. Clean enough to paste into the README as sample output.

## README for the PoC

Short and to the point: what it does, how to run it (no install beyond Python standard library if I can manage it, so it just runs), and what I'd build next - the obvious next step being to replace the mock fetchers with real NASA POWER and Sentinel calls and to move the rules behind the hybrid layer described in the design.

## Tests

A couple of focused tests on `recommend.py`: feed known indicator values, assert the expected interventions come back. The logic is the interesting part, so that's what gets tested.
