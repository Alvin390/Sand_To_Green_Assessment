# Phase 5 complete - RegenAI proof-of-concept

A small, runnable slice of RegenAI. Location in, two mocked indicators fetched,
a short list of justified interventions out. Done and tested.

## What I built

In `part2/poc/`:

- `models.py` - the shared dataclasses: `Location`, `IndicatorReading`,
  `Recommendation`. Fixing these shapes is what lets the mock and a future live
  API be interchangeable.
- `indicators.py` - the mocked fetchers for NDVI and 30-day rainfall. Mock is
  loud and clear in the docstrings, and deterministic (derived from a hash of
  the coordinates) so runs and tests are reproducible.
- `recommend.py` - the rules engine. Named, commented thresholds map indicator
  values to interventions. This is the deterministic guardrail layer from the
  design, in miniature.
- `regenai.py` - the CLI: resolve location (region name or lat/lon), fetch,
  recommend, print a readable report.
- `test_recommend.py` - tests for the rules.
- `README.md` - what it does, how to run, what I'd build next.

## How it reflects the design

The module split mirrors the architecture in the write-up: fetching is separate
from reasoning, so swapping a mock for a real Sentinel-2 or NASA POWER call
touches one file and leaves the rules and output untouched. Every recommendation
carries a justification that names the indicator and value behind it, which is
the "no citation, no recommendation" principle showing up in code.

It's standard library only, so it runs with nothing installed beyond Python.

## How I verified it

- Ran it by region name (`--region Nairobi`) and by coordinates
  (`--lat -1.29 --lon 36.82`): same location gives the same result, confirming
  the deterministic mock.
- Ran an unknown region (`--region Atlantis`): clean error listing the known
  regions, no traceback.
- `python -m pytest part2/poc`: 6 tests pass, covering the sparse/dry case, the
  healthy-cover case, moderate cover, the high-rainfall runoff flag, that every
  recommendation has a justification and valid confidence, and that the
  thresholds stay sensibly ordered.
- Corrected the sample output in the PoC README so it matches the script's
  actual output rather than a guessed one.

## Next

Phase 6: the top-level README (including the Swagger/OpenAPI and testing sections
you asked for), the MIT license, and a final polish pass over code, tests, and
tone across the whole repo.
