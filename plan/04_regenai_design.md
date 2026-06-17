# Phase 4 - RegenAI design write-up

This is the first of the two Part 2 deliverables. A 1 to 2 page design document for RegenAI, an agent that takes a location and recommends regenerative agriculture interventions backed by satellite and environmental data.

The brief is explicit that I don't build this. They want to see how I'd approach it. So the write-up needs opinions, not a survey. It should read like I sat with the problem, not like I summarized a textbook.

Lives at `part2/DESIGN.md`. It covers the four areas the brief asks for, in this order.

## a) Architecture and data flow

The shape I'll argue for: a thin orchestration layer (the "agent") sitting over four stages.

1. **Resolve location** - turn a region name or coordinates into a bounding box / point plus context (country, biome, maybe known land use)
2. **Gather indicators** - pull the environmental signals from their sources, normalize units, attach timestamps and quality flags
3. **Reason to recommendations** - the rules + LLM hybrid (see section c)
4. **Return with justification** - structured output: each intervention paired with the evidence that drove it and a confidence signal

I'll include a simple data-flow diagram in text/ASCII and call out where caching and a feature store fit, since satellite data is slow to fetch and expensive to recompute.

## b) Data sources

This is where being specific matters. I'll name real sources and how you actually get at them:

- **NASA POWER** - climate variables (rainfall, temperature, solar) via a simple REST API, no auth, good for a first cut
- **Copernicus / Sentinel-2** - high-res optical imagery for vegetation indices like NDVI, via the Copernicus Data Space / Sentinel Hub
- **MODIS** - coarser but long, consistent time series for vegetation trends
- **Google Earth Engine** - when you want to run the index math server-side over large areas instead of downloading rasters
- **SoilGrids** - soil properties (organic carbon, texture), which matter a lot for regen recommendations

For each I'll note access method, rough resolution and latency, and the catch (cloud cover, revisit time, auth, quota). The honest point: these don't share a coordinate system, cadence, or units, and a real chunk of the engineering is the normalization layer, not the model.

## c) Inputs to recommendations, and trustworthiness

My call: a rules + LLM hybrid, with the rules in charge of anything that must be correct.

- **Rules / deterministic layer** decides eligibility and hard constraints. If rainfall is below a threshold, certain interventions are off the table regardless of what a model thinks. This is the guardrail and it's auditable.
- **LLM layer** handles synthesis and explanation: weighing several signals, tailoring phrasing to context, drafting the justification. It works from the indicators and the rule output, not from raw vibes.

Keeping it trustworthy is the part I care most about:

- The LLM only sees retrieved, cited indicator values, and every recommendation has to point back to the data that supports it (grounding, not free association)
- Deterministic rules can veto an LLM suggestion, never the other way around
- Confidence is surfaced, and low-confidence or sparse-data cases are flagged for human review rather than presented as fact
- Outputs are structured and logged so a recommendation can be replayed and explained later

I'll note here that I used an LLM while designing this to probe edge cases in the recommendation logic, which is partly why the guardrail-first split is where I landed.

## d) Risks and what I'd validate first

Honest unknowns:

- **Data quality and gaps** - cloud cover wipes out optical reads; revisit times leave holes. How stale is too stale?
- **Agronomic validity** - a recommendation can be technically grounded and still wrong for the place. This needs domain experts in the loop, not just engineers.
- **LLM hallucination** - even grounded, models drift. The veto rules and required citations are the mitigation, but it needs measuring.
- **Generalization** - what works in one biome may not transfer. The rules likely need regional tuning.

First thing I'd validate: take a handful of locations with known ground truth or expert assessment and check whether the pipeline's recommendations line up. Cheap to do, and it tells you fast whether the whole premise holds before you invest in scaling the data plumbing.

## Tone

Plain, opinionated, first person where it fits. No buzzwords. Short diagram, a couple of small tables, prose that sounds like an engineer thinking out loud. One to two pages, not more.
