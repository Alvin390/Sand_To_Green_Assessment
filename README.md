# Sand to Green - backend assessment

This repo holds my submission for the Sand to Green backend internship take-home.
It's two separate pieces of work:

- **Part 1** is a working URL shortener: a FastAPI service with a small frontend,
  persistence, tests, and a Docker setup. It lives in `backend/` and `frontend/`.
- **Part 2** is a design exercise for **RegenAI**, an agent that recommends
  regenerative agriculture protocols from satellite data. It's a design write-up
  plus a small proof-of-concept, in `part2/`.

By Alvin Kariuki.

## Repo layout

```
backend/      FastAPI URL shortener (app + tests)
frontend/     the single-page UI, served by the backend
part2/        RegenAI: design write-up and proof-of-concept
plan/         the phase-by-phase plan I worked to
completed/    notes on what each phase actually delivered
docker-compose.yml, Dockerfile, .gitignore, LICENSE
```

The `plan/` and `completed/` folders are there on purpose. The brief cares about
how the work was reasoned and carried out, so the plan I wrote up front and the
notes on what each phase delivered are both in the history.

---

# Part 1 - the URL shortener

A service that takes a long URL and hands back a short code, redirects that code
to the original, and reports a bit of metadata. It handles duplicate URLs,
prevents code collisions, validates input, and rate-limits the create endpoint.

## Want to verify it before running anything?

If you'd rather confirm the behavior first, the test suite is the fastest way in.
It runs against a throwaway SQLite database, needs no Docker and no external
services, and covers the happy paths and the failure paths both.

You need Python 3.11+ and a virtual environment with the dependencies:

```bash
# from the repo root
python -m venv venv

# activate it
source venv/bin/activate        # macOS / Linux
venv\Scripts\Activate.ps1       # Windows PowerShell

pip install -r backend/requirements.txt
```

Then run the backend suite:

```bash
pytest backend
```

You should see 15 passing tests. They cover creating links, idempotency on
duplicate URLs, custom aliases (including taken and reserved ones), invalid and
non-http URLs, unknown-code 404s, click counting, and the rate limiter kicking
in.

The Part 2 proof-of-concept has its own small suite too:

```bash
python -m pytest part2/poc
```

## Running it with Docker (the primary way)

With Docker and Docker Compose installed:

```bash
docker compose up --build
```

That brings up the API against a Postgres container. Once it's up, open
**http://localhost:8000** for the UI, and **http://localhost:8000/docs** for the
interactive API docs.

> Note: I verified the app end to end through the local (venv) path below and the
> test suite. I could not run the Docker stack on my own machine because its WSL2
> backend is broken (the Docker Desktop engine wouldn't start), so the compose
> setup is correct by inspection rather than something I watched boot. If you hit
> any trouble with it, the venv path is a fully tested fallback.

## Running it locally without Docker (the fallback)

After the venv setup from the verify section above:

```bash
cd backend
uvicorn app.main:app --reload
```

Then open **http://localhost:8000**. No configuration is needed: with nothing
set, the app uses a local SQLite file, so it just runs. To point it at Postgres
instead, set `DATABASE_URL` (see `.env.example` for the format) and nothing in
the code changes.

## Exploring the API

FastAPI generates live, interactive documentation from the code, which is the
easiest way to poke at the endpoints without writing any client.

- **Swagger UI: http://localhost:8000/docs** - try every endpoint right in the
  browser. Expand `POST /shorten`, hit "Try it out", send a URL, and watch the
  response. Then take the code it returns and try `GET /api/info/{code}`.
- **ReDoc: http://localhost:8000/redoc** - the same API, in a cleaner read-only
  layout.
- **OpenAPI schema: http://localhost:8000/openapi.json** - the raw machine-
  readable spec, if you want to import it into Postman or generate a client.

The endpoints themselves:

| Method | Path | What it does |
|--------|------|--------------|
| `POST` | `/shorten` | Create a short code for a URL. Optional `custom_code`. |
| `GET`  | `/{code}` | Redirect (302) to the original URL. |
| `GET`  | `/api/info/{code}` | Metadata: original URL, created time, click count. |
| `GET`  | `/health` | Liveness check. |
| `GET`  | `/` | The frontend page. |

A quick taste from the command line:

```bash
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://sandtogreen.com/regenwise"}'
```

## Key design choices, and why

**7-character base62 codes.** base62 is digits plus both letter cases. Seven of
them gives 62^7, about 3.5 trillion combinations. Even at the brief's target of
100 million URLs, that's a fill ratio under 0.003%, so collisions are rare and
the few that happen are caught and retried. Six characters (~56 billion) would
clear 100M too, but collisions climb as the table fills; eight is just longer for
no benefit. The length is configurable if that calculus ever changes.

**Random codes, not a counter.** Encoding a sequential counter would be denser,
but it leaks how many links exist and lets people walk the namespace by guessing
neighbors. Random codes don't, at the cost of needing collision checks, which I
wanted anyway.

**Collisions are caught at the database, not just checked for.** The `code`
column has a unique index. On insert, if that constraint trips, the code is
regenerated and retried. A check-then-insert alone has a race window; the
constraint is the real guarantee.

**Duplicate URLs are idempotent for generated codes.** Shorten the same URL twice
and you get the same code back (HTTP 200, versus 201 for a fresh one), so the
table doesn't fill with duplicates. Lookups go through an indexed SHA-256 of the
URL rather than indexing the full URL text. The one documented exception is
custom aliases: asking for a specific name always creates a new mapping, because
that's a deliberate request, not an accident.

**302, not 301, on redirect.** A 301 gets cached hard by browsers, so the second
click never reaches the server and the click count goes stale. 302 keeps every
click visible. There's a tradeoff at very high read volume, covered below.

**In-memory rate limiting, honestly scoped.** The create endpoint is rate-limited
per client IP. It's a simple in-process limiter, which is plenty for a demo but
doesn't survive multiple workers or a restart. A real deployment would move this
to Redis or enforce it at the gateway. It's here to show the concern is on the
radar, not to pretend it's production-grade.

**SQLAlchemy so the datastore is a config switch.** SQLite for local dev,
Postgres for production, same code. Schema is created with `create_all` on
startup, which is fine for a fresh schema; a real deployment would use Alembic
migrations, since `create_all` can't evolve a table that already holds data.

**Errors never leak internals.** Bad input returns a clean 422, unknown codes a
404, a taken custom code a 409, rate-limited requests a 429. Anything unexpected
becomes a generic 500 with the real cause logged server-side, never sent to the
client.

## How I'd scale this to 100 million URLs

The good news is the read path is already shaped for it. A redirect is a single
indexed point lookup on `code`, which a B-tree handles well whether the table has
a thousand rows or a hundred million. Duplicate detection rides a second index on
the URL hash, so that stays fast too.

What I'd actually watch as the table grows:

- **Write throughput.** Creating links is the write path. Connection pooling and
  batched commits help; if a single writer became the bottleneck I'd look at
  partitioning by code prefix before reaching for full sharding.
- **The keyspace.** 100M against 3.5 trillion is a rounding error, so 7-char
  codes hold up. If the service ever grew toward the trillions, I'd bump the
  length, which is already a config value.
- **Rate-limit state.** The in-memory limiter doesn't scale past one process.
  This is the first thing I'd move to Redis.
- **Storage.** 100M rows of (code, URL, a little metadata) is tens of gigabytes.
  Comfortable for a single well-indexed Postgres instance, no exotic store needed.

## What I'd change for very high read traffic

Redirects dominate, and they're nearly all reads, so this is mostly a caching and
fan-out story.

- **Cache the hot codes.** Put `code -> URL` in Redis, or push it to a CDN edge.
  Short links follow a heavy long tail, so a cache absorbs most redirects and the
  database barely sees them.
- **Read replicas.** Lookups scale horizontally across replicas; the primary only
  takes writes.
- **Fix the click-count write.** Counting every redirect means a write on the
  hottest path, which fights the caching above. I'd decouple it: buffer
  increments (count in Redis, flush in batches) and accept that the count is
  eventually consistent. For most analytics needs that's fine.
- **Revisit 301 vs 302 here.** At extreme scale, a 301 lets browsers and CDNs
  cache the redirect and take load off entirely. The cost is losing exact
  per-click counts, which a CDN's edge logs can recover in aggregate. It's a
  deliberate tradeoff between offload and precision, and which way you go depends
  on how much the exact count matters.

---

# Part 2 - RegenAI

Two deliverables, both in `part2/`.

**The design write-up** covers the architecture, the satellite and environmental
data sources I'd use (NASA POWER, Sentinel-2/Copernicus, MODIS, Google Earth
Engine, SoilGrids), how the agent turns inputs into recommendations (a rules +
LLM hybrid where the rules hold the authority), and the main risks with what I'd
validate first.

> The design write-up is delivered as a separate PDF, so it isn't checked into
> this repo. The thinking behind it is captured in `plan/04_regenai_design.md`.

**The proof-of-concept** is in `part2/poc/` and it runs. It takes a location,
"fetches" NDVI and rainfall (mocked, clearly labelled, deterministic), and prints
a short list of interventions with justifications tied to the numbers.

```bash
python part2/poc/regenai.py --region Nairobi
python part2/poc/regenai.py --lat -1.29 --lon 36.82
```

Its own README in `part2/poc/` explains the structure, how to run the tests, and
what I'd build next.

---

## A note on tooling

I used Claude as a thought partner on this, the way I'd use any sharp tool:
bouncing architecture ideas around, drafting things to react to, and getting
through boilerplate faster. The decisions in here are ones I understood and made
on purpose, and the reasoning is mine. I verified the work the normal way - I
read it, ran it, and wrote the tests that prove the behavior, failure cases
included, rather than trusting that any of it worked because it looked right.

## License

MIT. See [LICENSE](LICENSE).
