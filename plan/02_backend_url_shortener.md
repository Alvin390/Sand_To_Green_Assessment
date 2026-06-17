# Phase 2 - The URL shortener backend

This is the heart of Part 1. The brief asks for an API that takes a long URL and gives back a short code, and redirects the code back to the URL. It also asks me to handle duplicate URLs and prevent collisions. I'm doing those plus a few things that show I thought about the real edges.

## Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `POST` | `/shorten` | Create a short code for a URL (auto or custom) |
| `GET`  | `/{code}` | Redirect (302) to the original URL |
| `GET`  | `/api/info/{code}` | Metadata: original URL, created time, click count |
| `GET`  | `/health` | Liveness check, returns ok |
| `GET`  | `/` | Serves the frontend page |

Routing order matters. The catch-all `/{code}` could swallow everything, so the API routes (`/api/...`, `/health`, `/docs`) and the static mount are registered first, and the code lookup validates the shape of the code before touching the database. Reserved words (`api`, `health`, `docs`, `static`, `shorten`) can't be used as custom codes, which avoids the clash entirely.

## Data model

One table, `short_links`:

- `id` - integer primary key
- `code` - string, unique, indexed (this is what we look up by)
- `original_url` - text
- `created_at` - timestamp, UTC
- `click_count` - integer, default 0
- `is_custom` - boolean, so we can tell generated codes from user-chosen ones

The unique index on `code` is doing real work: it's the lookup path for every redirect, and it's also the database-level guarantee against collisions. Even if two requests race, the unique constraint stops a duplicate code from ever landing.

## Short code generation

7 characters, base62 (`A-Z`, `a-z`, `0-9`).

The math: 62^7 is about 3.5 trillion codes. Even at the brief's 100 million URLs that's a fill ratio under 0.003%, so random generation almost never collides, and the few that do are caught and retried. 6 chars (~56 billion) would also clear 100M but with a higher collision rate as the table fills; 8 is needlessly long for the target. 7 is the sweet spot, and the length is configurable if that ever changes.

I'm generating codes randomly rather than encoding a sequential counter. A counter is denser but it leaks volume (anyone can see how many links exist and guess neighbors). Random codes don't, at the cost of needing collision checks, which I'm doing anyway.

**Collision handling:** generate a random code, try to insert, and if the unique constraint trips, generate a new one and retry. A small retry cap (say 5) guards against a pathological loop; hitting it would mean the keyspace is nearly full, which is its own alarm. Checking-then-inserting in two steps has a race window, so the real guard is the database constraint plus catching the integrity error on insert.

## Duplicate URLs

For auto-generated codes the service is idempotent: shorten the same URL twice and you get the same code back. This keeps the table from filling with duplicates and is the behavior most people expect.

The exception is custom codes. If someone explicitly asks for `/launch`, they get a new mapping even if that URL already has an auto code, because they asked for that specific alias. I'll document this clearly. The decision: idempotency is about not creating accidental duplicates, not about blocking someone from making an intentional alias.

## Validation

All of it server-side, through pydantic, before anything reaches the database.

- **URL:** must be a valid `http`/`https` URL. Reject other schemes (no `javascript:`, `file:`, `data:`). Enforce a sane max length (around 2048). Pydantic's URL type does the heavy lifting; I add the scheme allow-list on top.
- **Custom code:** allowed characters only (base62 plus maybe hyphen), length bounds, not a reserved word, not already taken (returns 409 if it is).

## Errors

Clean status codes, useful messages, never a stack trace or internal detail to the client:

- `422` - invalid URL or malformed custom code
- `404` - unknown code on redirect or info lookup
- `409` - requested custom code is already in use
- `429` - rate limit exceeded

A catch-all handler makes sure an unexpected error returns a generic 500 message, with the real detail logged server-side, not sent over the wire.

## Rate limiting

A small in-memory limiter on `POST /shorten`, keyed by client IP, allowing N requests per minute (configurable). This is deliberately simple. The README will say plainly that in-memory state doesn't survive multiple workers or restarts and that a real deployment uses Redis or a gateway-level limiter. It's here to show the concern is on my radar, not to pretend it's production-grade.

## Click tracking

Every redirect increments `click_count` for that code, then issues the 302. This is why 302 over 301: a 301 gets cached hard by browsers and the second click never reaches the server, so the count would be wrong. The count surfaces through `/api/info/{code}`.

## Security checklist for this phase

- All queries go through the ORM, no string-built SQL
- Inputs validated before the database is touched
- Error responses carry no file paths, SQL, or stack traces
- The redirect target is validated at creation, so we never redirect to a non-http(s) scheme

## Tests

pytest with httpx against the app, using a throwaway SQLite database per run:

- shorten a URL, get a code back
- shorten the same URL twice, get the same code (idempotency)
- redirect resolves and returns 302 to the right target
- unknown code returns 404
- invalid URL returns 422
- custom code works, and a taken custom code returns 409
- click count increments after a redirect
- rate limiter kicks in past the threshold

Happy paths and failure paths both. That's the point.
