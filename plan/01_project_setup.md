# Phase 1 - Project setup

Goal: get the skeleton in place so every later phase drops into a known structure. Nothing clever here, just the foundation done properly.

## Directory layout

```
/
|-- backend/            FastAPI application
|   |-- app/
|   |   |-- __init__.py
|   |   |-- main.py         app factory, routes wired up, static mount
|   |   |-- config.py       settings via pydantic-settings, read from env
|   |   |-- database.py     SQLAlchemy engine, session, Base
|   |   |-- models.py       ORM models
|   |   |-- schemas.py      pydantic request/response models
|   |   |-- shortener.py    code generation + core create/lookup logic
|   |   |-- rate_limit.py   simple in-memory limiter
|   |   |-- routes.py       endpoint handlers
|   |-- tests/
|   |   |-- conftest.py
|   |   |-- test_shorten.py
|   |   |-- test_redirect.py
|   |   |-- test_validation.py
|   |-- requirements.txt
|   |-- Dockerfile
|-- frontend/           static single-page UI
|   |-- index.html
|   |-- styles.css
|   |-- app.js
|-- part2/              RegenAI write-up + proof-of-concept
|-- plan/               these files
|-- docker-compose.yml
|-- .gitignore
|-- .env.example
|-- LICENSE
|-- README.md
```

The frontend is plain static files served by FastAPI itself. One service, one command. A JS framework would be overkill for a single form.

## Dependencies

Pinned in `backend/requirements.txt`. Starting set:

- `fastapi`
- `uvicorn[standard]`
- `sqlalchemy`
- `pydantic-settings`
- `python-dotenv`
- `psycopg2-binary` (Postgres driver, prod)
- `httpx` (test client)
- `pytest`
- `pytest-asyncio`

Versions get pinned to exact releases so a fresh clone builds the same thing I built.

## Configuration

All config comes from environment variables, read through a `Settings` object (pydantic-settings). `.env` is gitignored, `.env.example` is committed so anyone can see what knobs exist. The one that matters most is `DATABASE_URL`. Default is a local SQLite file; set it to a Postgres URL and nothing in the code changes.

Other settings: `RATE_LIMIT_PER_MINUTE`, `SHORT_CODE_LENGTH`, and a `BASE_URL` override in case the service sits behind a proxy (otherwise the short link is built from the incoming request).

## Database

SQLAlchemy with a single `Base`. For this assessment I'll call `Base.metadata.create_all()` on startup, which is fine for a fresh schema and keeps the run instructions to one step. The README will note that a real deployment uses Alembic migrations instead of create_all, since you can't evolve a live schema safely without them. I'm choosing the simpler path on purpose and saying so.

## Docker

A `Dockerfile` in `backend/` (slim Python base, install requirements, run uvicorn) and a top-level `docker-compose.yml` that brings up the API plus a Postgres container. SQLite is the zero-setup local path; Compose is the closer-to-prod path with Postgres wired in. Both get documented.

## .gitignore

Standard Python ignores plus the project-specific ones: `__pycache__/`, `*.pyc`, `.env`, `venv/`, `.venv/`, `*.db`, `*.sqlite3`, `.DS_Store`, `.vscode/`, `.idea/`, `node_modules/`.

Two extra entries matter: `SUPER_PROMPT.txt` and `assessment.md` are excluded. Those are my working materials, not part of the deliverable, and they stay local.

## Git

Author is set to Alvin Kariuki for this work. Commits are frequent and written like a person wrote them, not in rigid conventional-commit format for every change. The first commit is the scaffold and the plan.
