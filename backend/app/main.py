"""Application entry point.

Built with an app factory so tests can spin up a fresh instance when they need
one. The routes and the static frontend get wired in over the next phases; for
now the app boots, sets up the schema, and answers a health check.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Make sure the schema exists before the app starts taking traffic.
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="URL Shortener",
        description="A small, well-behaved URL shortener.",
        version="1.0.0",
        lifespan=lifespan,
    )

    @app.get("/health", tags=["meta"])
    def health() -> dict[str, str]:
        """Liveness probe. Cheap, no database access."""
        return {"status": "ok"}

    return app


app = create_app()
