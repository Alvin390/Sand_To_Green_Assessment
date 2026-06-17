# Phase 2 complete - the URL shortener backend

The core of Part 1 is done and tested. The API creates short links, redirects
them, reports metadata, counts clicks, validates input, and rate limits the
create endpoint.

## What I built

- `models.py` - the `short_links` table. Unique indexed `code`, plus an indexed
  `url_hash` (SHA-256 of the URL) for duplicate detection.
- `schemas.py` - request/response models. `HttpUrl` validates format and locks
  the scheme to http/https; custom codes are checked against a character pattern.
- `shortener.py` - the real logic: base62 code generation, hashing, lookups,
  idempotent creation, custom-code handling, collision retry, atomic click bump.
- `rate_limit.py` - a small in-memory sliding-window limiter with a lock.
- `routes.py` - the four endpoints, kept thin, translating domain errors to HTTP.
- `main.py` - wired the router in and added two exception handlers.
- A pytest suite plus `pytest.ini` and `conftest.py`.

## How the tricky bits work

**Collision handling.** Generated codes are random base62. On insert, if the
unique constraint trips, the code rolls back and tries again, up to five times.
The database constraint is the real guard, not the pre-check, so a race between
two requests can't sneak a duplicate through.

**Duplicate URLs.** Generated codes are idempotent per URL. The same URL returns
its existing code (HTTP 200) instead of making a new one (HTTP 201). Lookups go
through the indexed hash, then confirm the URL string to rule out a hash clash.
Custom codes are the documented exception: asking for a named alias always makes
a new mapping, since that's an intentional request, not an accident.

**Status codes.** 201 for a freshly created link, 200 when an existing one was
reused, 302 on redirect (so clicks aren't lost to browser caching), 404 for
unknown codes, 409 for a taken custom code, 422 for bad input, 429 when rate
limited. The catch-all handler turns anything unexpected into a clean 500 with
the real cause logged server-side, never sent to the client.

**Routing order.** `/health`, the docs routes, and `/api/info/{code}` are all
registered or shaped so the catch-all `/{code}` can't swallow them. Reserved
words (`api`, `health`, `docs`, ...) are also blocked as custom codes.

## Where it lives

```
backend/app/models.py       ShortLink table
backend/app/schemas.py      request/response validation
backend/app/shortener.py    code gen, lookups, create, click counting
backend/app/rate_limit.py   in-memory limiter
backend/app/routes.py       POST /shorten, GET /{code}, GET /api/info/{code}
backend/app/main.py         router + error handlers
backend/tests/              pytest suite
```

## How I verified it

- `pytest`: 15 tests pass. They cover the happy paths and the failure paths -
  idempotency, custom codes, taken/reserved codes, invalid and non-http URLs,
  malformed custom codes, unknown-code 404s, click counting, and the rate limit
  kicking in past its threshold.
- A separate end-to-end smoke run through the real startup hook: created a link
  (201, 7-char code), redirected it (302 to the original), read its info (clicks
  counted), and confirmed a duplicate came back 200 with the same code. Cleaned
  up the local artifacts afterward.

## Next

Phase 3: the frontend. A single, deliberately-designed page served by FastAPI
that shortens a URL, shows the result with copy-to-clipboard, and surfaces the
click count.
