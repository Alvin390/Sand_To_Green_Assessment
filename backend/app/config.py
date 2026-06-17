"""Application settings.

Everything here can be overridden with environment variables or a .env file at
the repo root. Defaults are picked so local development needs zero setup: with
nothing configured the service runs on a local SQLite file.
"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_PACKAGE_DIR = Path(__file__).resolve().parent
_BACKEND_DIR = _PACKAGE_DIR.parent


def _find_root() -> Path:
    """Find the project root from the file location rather than the working dir.

    Walks up from this file until it hits something that looks like the root.
    Doing it this way keeps paths stable whether the app is started from the
    repo root, the backend folder, or inside the container.
    """
    markers = ("frontend", ".git", "docker-compose.yml")
    for parent in Path(__file__).resolve().parents:
        if any((parent / marker).exists() for marker in markers):
            return parent
    return _BACKEND_DIR.parent


ROOT_DIR = _find_root()


def _default_database_url() -> str:
    db_path = (_BACKEND_DIR / "shortener.db").as_posix()
    return f"sqlite:///{db_path}"


def _find_frontend_dir() -> Path:
    for parent in Path(__file__).resolve().parents:
        candidate = parent / "frontend"
        if candidate.is_dir():
            return candidate
    return ROOT_DIR / "frontend"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Blank means "use the SQLite default". Set a Postgres URL for production.
    database_url: str = ""
    short_code_length: int = 7
    rate_limit_per_minute: int = 20
    # Blank means "derive the short-link host from the incoming request".
    base_url: str = ""

    @property
    def resolved_database_url(self) -> str:
        return self.database_url or _default_database_url()

    @property
    def frontend_dir(self) -> Path:
        return _find_frontend_dir()


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
