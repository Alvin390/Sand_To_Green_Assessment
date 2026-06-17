# Phase 6 complete - README and polish

The last phase. The code was already working; this was about making the repo
something a stranger can run and understand, and giving it a final once-over.

## What I produced

- **`README.md`** at the repo root. It explains both parts, the layout, and for
  Part 1 it covers running with Docker, running locally, and the design questions
  the brief asks about (design choices, scaling to 100M URLs, very high read
  traffic). It includes the two sections requested:
  - **Exploring the API** via Swagger UI (`/docs`), ReDoc (`/redoc`), and the
    raw OpenAPI schema (`/openapi.json`), so an assessor can try every endpoint
    in the browser.
  - **A tests-first section** right up front, so anyone who wants to verify the
    behavior before running the app (Docker or local) can set up a venv and run
    the suites.
- **`LICENSE`** - MIT, copyright Alvin Kariuki.
- **The tooling note** - one honest paragraph naming the AI tool used, making
  clear the decisions and reasoning are mine, and how I verified the work.

## The final pass

- **Linting.** Installed ruff and ran it over `backend/` and `part2/poc`. All
  checks pass, so the code is PEP 8 clean.
- **Tests.** Ran both suites one more time from a clean state: 15 passing in the
  backend, 6 in the proof-of-concept. 21 total, green.
- **Honesty check on the docs.** Corrected the PoC README's sample output to
  match what the script actually prints, and the top-level README is explicit
  about the one thing I could not verify firsthand (see below).

## The Docker caveat, stated plainly

I verified the app end to end through the local venv path and the test suite. I
could not run the Docker Compose stack on my own machine: Docker Desktop is set
to the WSL2 backend, and WSL2 is broken here (no installed distribution, missing
kernel), so the engine wouldn't start. The Dockerfile and compose file are
correct by inspection but I did not watch them boot. The README says this in as
many words rather than implying a clean Docker run I didn't actually do.

## Where things stand

Both parts are complete. Part 1 runs, is tested, and is documented. Part 2 has
its design write-up (delivered separately as a PDF) and a runnable, tested
proof-of-concept. The git history reads as a sequence of natural, human commits
across all six phases.
