# Overview and approach

This repo is my submission for the Sand to Green backend internship take-home. It has two parts that don't really overlap, so I've kept them in separate folders and treated them as separate pieces of work.

**Part 1** is a working URL shortener: a FastAPI service with a small frontend, persistence, tests, and a Docker setup. **Part 2** is a design exercise for RegenAI, an agent that recommends regenerative agriculture protocols from satellite data. That part is a write-up plus a small proof-of-concept script, not a real system.

The brief says to expect roughly four hours and that they care more about reasoning and structure than about a finished product. I've taken that seriously. The aim is clean, defensible work where the ambiguous calls are written down, not a kitchen sink of features.

## Decisions at a glance

| Area | Choice | Short reason |
|------|--------|--------------|
| Language | Python 3.11+ | Comfortable, great async story with FastAPI |
| Web framework | FastAPI | Async, type hints, automatic validation and docs |
| ORM / DB | SQLAlchemy, SQLite for dev, Postgres for prod | DB swap becomes a config change, not a rewrite |
| Short codes | 7-char base62 | ~3.5 trillion combinations, see phase 02 for the math |
| Custom codes | Supported, optional | Falls back to generated when not provided |
| Duplicate URLs | Idempotent for auto codes | Same URL returns the same auto code; custom is the exception |
| Redirect | HTTP 302 | Keeps redirects uncached so click counts stay accurate |
| Rate limiting | In-memory, on the create endpoint | Enough for a demo, Redis noted as the real-world path |
| Tests | pytest + httpx | Async-friendly, exercises the app through the API |
| Run method | Docker Compose first, venv fallback | One command to run, but no Docker requirement |

## How the work is broken up

The `plan/` files map to the order I'll build in:

- `01_project_setup.md` - repo layout, dependencies, Docker, config, git
- `02_backend_url_shortener.md` - the API, data model, code generation, validation
- `03_frontend_ui.md` - the single-page UI and its design direction
- `04_regenai_design.md` - the Part 2 design write-up
- `05_regenai_poc.md` - the Part 2 proof-of-concept script
- `06_readme_and_polish.md` - top-level README, license, final checks

Each phase ends in a working, committed state. I'm making frequent local commits so the history reads like the work actually happened, which it did.

## A note on how I planned this

I used an AI assistant to pressure-test assumptions while planning - things like which edge cases in the shortener were worth handling and where the RegenAI design could fall over. The choices written down here are mine and I can defend each one. The tool helped me get to them faster and poke holes in the weak spots.
