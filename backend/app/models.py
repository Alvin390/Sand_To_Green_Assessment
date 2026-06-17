"""Database models.

One table does the whole job here. The interesting columns are `code` (the
lookup key for every redirect) and `url_hash` (an indexed fingerprint of the
original URL, used to find duplicates without indexing the full URL text).
"""
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ShortLink(Base):
    __tablename__ = "short_links"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # The short code itself. Unique and indexed: this is the redirect hot path
    # and the database-level guarantee against collisions in one column.
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)

    original_url: Mapped[str] = mapped_column(String(2048), nullable=False)

    # SHA-256 of the original URL. Indexing this instead of the full URL keeps
    # duplicate detection fast and side-steps index size limits on long URLs.
    url_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    click_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Tells generated codes apart from ones a user asked for by name.
    is_custom: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
