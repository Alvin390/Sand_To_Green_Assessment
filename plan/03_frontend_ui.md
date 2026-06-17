# Phase 3 - The frontend

The brief for Part 1 only strictly needs an API, but a small UI makes the thing feel real and gives the reviewer something to click. The one hard requirement I'm holding myself to: it should not look like a default form. It should look like someone made decisions.

## Scope

A single page that does one job well:

- A field for the long URL
- An optional field for a custom code, tucked away so it doesn't clutter the common case
- A button to shorten
- A result area showing the short link with a one-click copy button
- Clear error states (invalid URL, code taken, rate limited)
- After a result, a small line showing the click count from the info endpoint

No framework. Plain HTML, CSS, and a small amount of vanilla JS using `fetch`. For a single form, React would be more setup than substance.

## Design direction

The visual language nods to the company without being on the nose. Sand to Green - so a palette that moves from warm sand tones to a grounded green, used sparingly. The feel I'm after: calm, a bit editorial, generous whitespace, real typography rather than the browser default.

Specifics I'm committing to:

- A considered type choice (a clean sans for UI, possibly a serif accent for the heading) loaded with a system fallback so it still works offline
- A restrained palette: an off-white sand background, a deep green for the primary action, muted tones for secondary text
- Soft, intentional spacing and a single focal card rather than a full-width form
- Real states: hover, focus-visible outlines for keyboard users, a loading state on the button, success and error styling that actually differ
- Copy-to-clipboard that confirms it copied

## Behavior

- Submit calls `POST /shorten`, shows the returned short link, and copies on click
- Empty or clearly invalid input is caught client-side for fast feedback, but the server is still the real validator
- Server errors map to readable messages, never a raw status code dump
- The page reads the info endpoint to show the click count after creation

## Responsiveness and accessibility

Mobile-friendly is listed as a nice-to-have, so I'll do it: the card and type scale down cleanly on a phone. Accessibility basics are not optional in my book - labelled inputs, visible focus, sufficient contrast, and the whole flow usable from the keyboard.

## How it's served

FastAPI mounts the `frontend/` directory as static files and serves `index.html` at `/`. Keeps it to one running service and one set of run instructions.
