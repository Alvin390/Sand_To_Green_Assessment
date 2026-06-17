"""Database engine, session factory, and the declarative base.

The engine is built from a single URL, so switching between SQLite (local) and
Postgres (production) is a config change and nothing more.
"""
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from .config import settings

_database_url = settings.resolved_database_url

# SQLite hands a connection to one thread by default. FastAPI serves requests
# from a threadpool, so it needs this flag. Postgres has no such restriction.
_connect_args = (
    {"check_same_thread": False} if _database_url.startswith("sqlite") else {}
)

engine = create_engine(_database_url, connect_args=_connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()


def get_db() -> Iterator[Session]:
    """FastAPI dependency that yields a session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create any tables that don't exist yet.

    This is enough for a fresh schema in an assessment-sized project. A real
    deployment would manage schema changes through Alembic migrations, since
    create_all can't evolve a table that already has data in it.

    Models must already be imported (so they've registered on Base) before this
    runs. The app's startup path imports them via the router.
    """
    Base.metadata.create_all(bind=engine)
