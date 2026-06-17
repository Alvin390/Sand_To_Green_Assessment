# Executive summary - what was delivered

This is the high-level account of the whole submission, written after everything
was built and tested. The phase-by-phase notes (`01` through `06`) have the
detail; this is the overview.

## The short version

Both parts of the assessment are done. Part 1 is a working, tested URL shortener
with a polished UI. Part 2 is a design write-up for RegenAI plus a small, runnable
proof-of-concept. Everything that can be verified has been, and the one thing
that couldn't (a live Docker run, blocked by a broken WSL2 backend on the build
machine) is stated openly in the README rather than glossed over.

## Part 1 - URL shortener

A FastAPI service backed by SQLAlchemy, with a single-page frontend it serves
itself.

- **Endpoints:** create (`POST /shorten`), redirect (`GET /{code}`, 302),
  metadata (`GET /api/info/{code}`), and a health check. Interactive docs at
  `/docs`.
- **Codes:** 7-character base62, generated randomly, with collision retries
  guaranteed by a unique index rather than a hopeful pre-check.
- **Behavior the brief asked about:** duplicate URLs are idempotent for generated
  codes; custom aliases are supported as a documented exception; invalid URLs get
  a 422, unknown codes a 404, taken aliases a 409, and errors never leak
  internals.
- **Extras that show intent:** click counting, an in-memory rate limiter (scoped
  honestly in the docs), and a config-only switch between SQLite and Postgres.
- **Frontend:** a deliberately designed page ("Sprout"), sand-to-green palette,
  copy-to-clipboard, accessible and mobile-friendly, no framework.
- **Tests:** 15 pytest cases over happy and failure paths.

The README answers the three required questions in prose: the key design choices
and why, how I'd scale to 100 million URLs, and what I'd change for very high
read traffic.

## Part 2 - RegenAI

- **Design write-up** (delivered as a separate PDF, kept out of the repo by
  design): architecture and data flow, specific real data sources, a rules + LLM
  hybrid where deterministic rules hold authority over the model, and an honest
  risks section with a cheap first validation.
- **Proof-of-concept** (`part2/poc/`, runnable, 6 passing tests): location in,
  two mocked-but-clearly-labelled indicators fetched, a short list of justified
  interventions out. Structured so a real API drops in without disturbing the
  rules or output.

## How it was verified

- 21 tests pass in total (15 backend, 6 proof-of-concept).
- The code is PEP 8 clean (ruff, no findings).
- The backend was exercised end to end on a live server: the page and all static
  assets load, and the full shorten -> redirect -> info flow works including
  click counting and idempotency.
- The proof-of-concept was run both by region name and by coordinates, plus an
  error path.

## The one honest gap

The Docker Compose stack was not run firsthand because the build machine's WSL2
backend is broken, so Docker Desktop's engine wouldn't start. The Dockerfile and
compose file are written correctly, and the local venv path (the documented
fallback) is fully tested. This is called out in the README.

## How to pick it up

Start at the root `README.md`. To verify before running anything, set up a venv
and run `pytest backend` and `python -m pytest part2/poc`. To run the app, either
`docker compose up --build` or, locally, `uvicorn app.main:app` from `backend/`,
then open `http://localhost:8000` and `/docs`.
