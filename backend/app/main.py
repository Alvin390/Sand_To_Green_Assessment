"""Application entry point.

Built with an app factory so tests can spin up a fresh instance when needed.
The static frontend gets mounted in the next phase; here we wire the API routes
and the error handlers that keep internal details off the wire.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .config import settings
from .database import init_db
from .routes import router

logger = logging.getLogger("url_shortener")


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

    # Serve the single-page frontend. The assets live behind /static (which is a
    # reserved code, so a custom alias can't shadow it) and index.html answers
    # the root. Both paths are distinct from the /{code} catch-all.
    frontend_dir = settings.frontend_dir
    if frontend_dir.is_dir():
        app.mount(
            "/static", StaticFiles(directory=frontend_dir), name="static"
        )

        @app.get("/", include_in_schema=False)
        def index() -> FileResponse:
            return FileResponse(frontend_dir / "index.html")

    # Registered after /health, the docs routes, and the root so the catch-all
    # redirect at /{code} can't swallow them.
    app.include_router(router)

    @app.exception_handler(RequestValidationError)
    async def on_validation_error(request: Request, exc: RequestValidationError):
        # Flatten pydantic's error list into one clean, non-technical message.
        first = exc.errors()[0]
        field = first.get("loc", ["input"])[-1]
        message = first.get("msg", "Invalid input")
        return JSONResponse(status_code=422, content={"detail": f"{field}: {message}"})

    @app.exception_handler(Exception)
    async def on_unexpected_error(request: Request, exc: Exception):
        # Log the real cause server-side; never leak it to the client.
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "Something went wrong on our end."},
        )

    return app


app = create_app()
