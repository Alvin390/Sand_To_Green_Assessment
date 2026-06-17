# Phase 4 complete - RegenAI design write-up

The first Part 2 deliverable is written: a design document for RegenAI, the agent
that recommends regenerative interventions from satellite data.

## What I produced

`part2/DESIGN.md`, covering the four areas the brief asks for:

1. **Architecture and data flow** - a thin orchestrating agent over five stages
   (resolve location, fetch indicators, normalize, recommend, build response),
   with a text diagram. Two things I argue for early: a normalization layer,
   because the sources disagree on units and cadence, and fetcher-level caching,
   because satellite reads are slow and quota-limited.
2. **Data sources** - a table of real ones (NASA POWER, Sentinel-2/Copernicus,
   MODIS, Google Earth Engine, SoilGrids) with what each gives, how to access it,
   and its catch. Plus a stated starting point: POWER for rainfall, Sentinel-2
   for NDVI.
3. **Recommendation logic** - a rules + LLM hybrid where the rules hold authority
   and the LLM does the synthesis and wording. The trustworthiness section is the
   core: citations required, rules can veto the model, confidence surfaced, low
   confidence routed to a human, outputs logged and replayable.
4. **Risks and what to validate first** - data gaps, agronomic validity, model
   drift, generalization across biomes. The cheap first check: run known
   ground-truth locations through the pipeline and see if the output holds up.

## Note on where this file lives

`part2/DESIGN.md` is intentionally gitignored. The plan was to deliver the
write-up as a separate PDF, so it stays out of the public repo. Its planning
file, `plan/04_regenai_design.md`, is committed, and so is this completion note.

The write-up carries the author's name and includes one natural mention of using
an LLM to stress-test the recommendation rules during design, in line with the
honest-disclosure approach used across the submission.

## How I verified it

This one is prose, so verification is a read-through: confirmed it covers all
four required areas, names specific real data sources with access details, takes
a clear position on the recommendation approach rather than hedging, and reads
like an engineer with opinions wrote it. No em dashes, no buzzwords.

## Next

Phase 5: the proof-of-concept script that turns this design into a small,
runnable slice.
