# Phase 6 - README and polish

The last phase. By now the code works; this is about making sure someone who didn't build it can run it and follow the thinking. The brief is clear that the README and write-up are part of what's being judged, so this isn't an afterthought.

## Top-level README

The front door to the repo. It explains what's here and points at the two parts. Sections:

- What this is, in a couple of sentences
- Repo layout (the folder map)
- Part 1: quick start, with Docker first and venv second
- Part 1: how to run the tests
- Link through to the deeper Part 1 notes and the Part 2 design doc
- A short, honest note on tooling
- License

## Part 1 design notes

The brief asks the Part 1 README to cover three things specifically, so these get real answers, not hand-waving:

- **Key design choices and why** - the base62/7-char decision, random vs counter codes, idempotency for auto codes, 302 for accurate click counts, in-memory rate limiting and its limits, SQLAlchemy so the DB swap is config not code
- **Scaling to 100 million URLs** - where the single-table design holds and where it strains. The lookup is an indexed point query, which scales well; the pressure points are write throughput, the keyspace fill ratio (7 chars stays comfortable at 100M), and connection handling. Talk about read replicas, caching the hot codes, and partitioning/sharding by code if it ever came to that.
- **Very high read traffic** - redirects are the hot path. Put a cache (Redis or a CDN edge) in front of the lookup so most redirects never hit the database, accept eventual consistency on the click count by buffering increments, and scale reads horizontally with replicas. This is also where I'd revisit 302 vs 301 and the click-count tradeoff.

I'll write this as prose with the reasoning visible, not a bullet dump.

## A note on tooling

One short paragraph, conversational. The honest version: an AI assistant was a thought partner throughout - bouncing architecture ideas around, drafting things to react to, and speeding up boilerplate. Every decision in the repo is one I understood and made on purpose. The reasoning is mine. Kept to a paragraph, not a disclaimer.

## License

MIT, with Alvin Kariuki as the copyright holder. Standard choice for something public like this.

## Final checks before I call it done

Running through the coding and security checklists from my own setup:

- No duplicated logic, names that explain themselves, comments that cover the why
- Inputs validated before they hit the database, ORM only, no raw SQL
- Errors return clean messages, never stack traces or internal paths
- `.env` gitignored, dependencies pinned, `SUPER_PROMPT.txt` and `assessment.md` excluded
- Tests cover happy and failure paths, and they pass
- Code formatted and linted (black / ruff or equivalent)
- README run instructions actually work from a clean checkout

## A pass for tone

Last thing: read back through every README, comment, and commit message to make sure it sounds like a person. No buzzwords, no robotic parallel bullets, no em dashes. If anything reads like it came out of a machine, rewrite it.
