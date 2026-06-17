"""Core shortener logic: code generation, lookups, and creation.

Kept separate from the HTTP layer so the rules here can be read and tested
without dragging FastAPI into it.
"""
import hashlib
import secrets
import string

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .models import ShortLink

# base62: digits and both cases. No look-alike trimming on purpose, since codes
# are clicked, not typed by hand, and the full alphabet keeps the keyspace big.
_ALPHABET = string.ascii_letters + string.digits

# If we can't find a free code in this many tries, the keyspace is effectively
# full, which is a capacity alarm rather than a routine retry.
_MAX_COLLISION_RETRIES = 5

# Paths the app owns. A custom code can't shadow one of these.
RESERVED_CODES = {
    "api",
    "health",
    "docs",
    "redoc",
    "openapi.json",
    "static",
    "shorten",
}


class ReservedCode(Exception):
    """Raised when a custom code clashes with a path the app reserves."""


class CodeAlreadyExists(Exception):
    """Raised when a requested custom code is already taken."""


class CodeGenerationError(Exception):
    """Raised when no free code could be generated after several attempts."""


def generate_code(length: int) -> str:
    """Return a random base62 code. `secrets` keeps the codes unguessable."""
    return "".join(secrets.choice(_ALPHABET) for _ in range(length))


def hash_url(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()


def get_by_code(db: Session, code: str) -> ShortLink | None:
    return db.execute(
        select(ShortLink).where(ShortLink.code == code)
    ).scalar_one_or_none()


def _find_existing_for_url(db: Session, url: str, url_hash: str) -> ShortLink | None:
    """Find a generated link for this exact URL, if one exists.

    Matches on the indexed hash first, then confirms the URL string to rule out
    the (vanishingly unlikely) hash collision. Custom links are skipped so a
    user-chosen alias never gets returned in place of a fresh generated code.
    """
    rows = db.execute(
        select(ShortLink).where(ShortLink.url_hash == url_hash)
    ).scalars().all()
    for row in rows:
        if row.original_url == url and not row.is_custom:
            return row
    return None


def create_short_link(
    db: Session,
    *,
    url: str,
    custom_code: str | None,
    code_length: int,
) -> tuple[ShortLink, bool]:
    """Create (or reuse) a short link.

    Returns the link and a flag for whether it was newly created, so the caller
    can answer 201 for new resources and 200 when an existing one was reused.
    """
    url_hash = hash_url(url)

    if custom_code:
        return _create_with_custom_code(db, url, url_hash, custom_code), True

    # Generated codes are idempotent per URL: shorten the same link twice and
    # you get the same code back instead of piling up duplicates.
    existing = _find_existing_for_url(db, url, url_hash)
    if existing is not None:
        return existing, False

    return _create_with_generated_code(db, url, url_hash, code_length), True


def _create_with_custom_code(
    db: Session, url: str, url_hash: str, custom_code: str
) -> ShortLink:
    if custom_code.lower() in RESERVED_CODES:
        raise ReservedCode(custom_code)

    if get_by_code(db, custom_code) is not None:
        raise CodeAlreadyExists(custom_code)

    link = ShortLink(
        code=custom_code, original_url=url, url_hash=url_hash, is_custom=True
    )
    db.add(link)
    try:
        db.commit()
    except IntegrityError:
        # Another request grabbed the same code between our check and commit.
        db.rollback()
        raise CodeAlreadyExists(custom_code)
    db.refresh(link)
    return link


def _create_with_generated_code(
    db: Session, url: str, url_hash: str, code_length: int
) -> ShortLink:
    for _ in range(_MAX_COLLISION_RETRIES):
        link = ShortLink(
            code=generate_code(code_length),
            original_url=url,
            url_hash=url_hash,
            is_custom=False,
        )
        db.add(link)
        try:
            db.commit()
        except IntegrityError:
            # Code already in use. Roll back and try a fresh one. The unique
            # constraint, not the earlier check, is the real collision guard.
            db.rollback()
            continue
        db.refresh(link)
        return link
    raise CodeGenerationError("ran out of attempts to allocate a unique code")


def register_click(db: Session, code: str) -> None:
    """Bump the click counter atomically so concurrent hits don't lose counts."""
    db.execute(
        update(ShortLink)
        .where(ShortLink.code == code)
        .values(click_count=ShortLink.click_count + 1)
    )
    db.commit()
