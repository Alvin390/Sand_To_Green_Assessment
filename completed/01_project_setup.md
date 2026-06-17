# Phase 1 complete - project setup

What this phase set out to do: get the repo skeleton in place so every later
phase has a known structure to drop into. Done and verified.

## What I built

- Initialized the git repo (default branch `main`) with the author set to
  Alvin Kariuki.
- Created the directory layout: `backend/app/`, `frontend/` (filled in later),
  `part2/` (later), `plan/`, and `completed/`.
- Wrote the `.gitignore`, including the project-specific exclusions:
  `SUPER_PROMPT.txt`, `assessment.md`, and `part2/DESIGN.md` (the write-up is
  delivered separately as a PDF).
- Pinned dependencies in `backend/requirements.txt`.
- Added the Docker setup: `backend/Dockerfile` plus a root `docker-compose.yml`
  that runs the API against a Postgres container.
- Added `.env.example` documenting every setting, with defaults that let local
  dev run with no configuration at all.
- Wrote the core app modules: `config.py`, `database.py`, and a minimal
  `main.py` exposing `/health`.

## How I did it

The config layer is the piece worth calling out. `config.py` finds the repo
root from the file's own location rather than the current working directory, so
paths stay correct whether you launch from the repo root, from `backend/`, or
inside the container. `DATABASE_URL` defaults to a local SQLite file, which is
what makes "just run it" work with zero setup. Point that one variable at
Postgres and nothing in the code changes.

`database.py` sets `check_same_thread=False` only for SQLite, since FastAPI
serves from a threadpool and SQLite would otherwise complain. `init_db()` uses
`create_all` for simplicity and the docstring says plainly that production would
use Alembic instead.

`main.py` uses an app factory and a lifespan hook that runs `init_db()` on
startup, so the schema is ready before the first request.

## Where it lives

```
backend/app/config.py      settings, root/frontend path discovery
backend/app/database.py    engine, session, Base, init_db
backend/app/main.py        app factory, lifespan, /health
backend/requirements.txt   pinned deps
backend/Dockerfile         API image (Python 3.12 slim)
docker-compose.yml         API + Postgres
.gitignore, .env.example   repo hygiene and config template
```

## How I verified it

- Created a virtual environment and installed the pinned requirements without
  errors.
- Booted the app through FastAPI's `TestClient` and called `/health`: returned
  `200` with `{"status": "ok"}`.
- Ran `git add -A --dry-run` to confirm the staging set is exactly the source
  files and plan, with `venv/`, the SQLite file, caches, and my working
  materials all correctly ignored.

## Next

Phase 2: the actual shortener. Data model, code generation with collision
handling, the create/redirect/info endpoints, validation, rate limiting, and the
pytest suite.
