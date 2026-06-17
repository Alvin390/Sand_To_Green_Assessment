# Phase 3 complete - the frontend

Part 1 now has a face. A single page, served by FastAPI itself, that shortens a
URL and shows the result. It's built to look considered rather than default.

## What I built

- `frontend/index.html` - the page markup: a single focal card with the form,
  an optional custom-alias field behind a disclosure toggle, a result panel, and
  a status area.
- `frontend/styles.css` - the look. A sand-to-green palette that nods to the
  company name, a serif heading against a clean sans body, soft shadow, and real
  interaction states.
- `frontend/app.js` - the behaviour. Vanilla JS, no framework or build step.
- `frontend/favicon.svg` - a small sprout mark, so there's no favicon 404 and
  the tab looks finished.
- Wired `main.py` to mount the assets at `/static` and serve `index.html` at `/`.

## Design decisions

The name is **Sprout**, which fits the regenerative theme: a short code grows
back into the full URL, the way a sprout grows from a seed. It gives the page a
small identity without pretending to be the company's own product.

Choices I made on purpose:

- **System fonts, no web-font download.** The page is fast and works offline.
  A deliberate serif stack for the heading gives it character; the body uses the
  platform sans.
- **One card, lots of breathing room.** Not a full-width form. The custom alias
  is tucked behind a toggle so the common case stays uncluttered.
- **Real states.** Focus rings for keyboard users, a loading state on the button
  while the request is in flight, distinct success and error styling, and a copy
  button that confirms it copied.
- **Accessibility.** Labelled inputs, an `aria-live` region so results and errors
  are announced, visible focus, and a `prefers-reduced-motion` fallback.
- **Mobile.** The card and type scale down cleanly under 520px.

The server stays the real validator. The client does light checks (empty input)
for fast feedback, then shows whatever message the API returns.

## Where it lives

```
frontend/index.html     page markup
frontend/styles.css     palette, layout, states
frontend/app.js         form submit, copy, custom-alias toggle
frontend/favicon.svg    sprout mark
backend/app/main.py     /static mount + "/" route
```

## How I verified it

- Re-ran the backend suite after wiring the static mount: still 15 passing.
- Ran a live uvicorn server and checked it end to end:
  - `/` returns 200 `text/html` and contains the page.
  - `/static/styles.css`, `/static/app.js`, and `/static/favicon.svg` all return
    200 with the right content types.
  - Shortened a URL through the live API and got a code and short link back.
  - Following the code returned a 302 and bumped the click count to 1, confirmed
    through `/api/info/{code}`.
- Stopped the server and cleaned up the local database file.

## Next

Part 1 is feature-complete. Phases 4 to 6 (the RegenAI design write-up, the
proof-of-concept, and the top-level README plus final polish) come next, on your
go-ahead.
