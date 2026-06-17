"""Shared test fixtures.

Each test gets its own throwaway SQLite database in a temp directory, wired in
by overriding the `get_db` dependency. The app's own startup hook is skipped (we
don't enter the TestClient as a context manager) so tests never touch the real
local database.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import models  # noqa: F401  (import registers the model on Base)
from app.database import Base, get_db
from app.main import app
from app.rate_limit import limiter


@pytest.fixture
def client(tmp_path):
    db_path = (tmp_path / "test.db").as_posix()
    engine = create_engine(
        f"sqlite:///{db_path}", connect_args={"check_same_thread": False}
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    # Start each test with a clean rate-limit window so tests don't bleed into
    # each other through the shared in-memory limiter.
    limiter.reset()

    test_client = TestClient(app)
    yield test_client

    app.dependency_overrides.clear()
    engine.dispose()
