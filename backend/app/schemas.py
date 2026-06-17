"""Request and response shapes.

Pydantic validates everything here before it reaches the database. `HttpUrl`
does the heavy lifting on URL format and restricts the scheme to http/https,
so other schemes (javascript:, file:, data:) are rejected for free.
"""
import re
from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl, field_validator

_CUSTOM_CODE_PATTERN = re.compile(r"^[A-Za-z0-9_-]{3,32}$")
_MAX_URL_LENGTH = 2048


class ShortenRequest(BaseModel):
    url: HttpUrl
    custom_code: str | None = Field(
        default=None,
        description="Optional. Letters, numbers, hyphen, underscore. 3-32 chars.",
    )

    @field_validator("url", mode="before")
    @classmethod
    def _cap_url_length(cls, value: object) -> object:
        # Reject overly long URLs before pydantic parses them.
        if isinstance(value, str) and len(value) > _MAX_URL_LENGTH:
            raise ValueError(f"URL must be at most {_MAX_URL_LENGTH} characters")
        return value

    @field_validator("custom_code")
    @classmethod
    def _check_custom_code(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            return None
        if not _CUSTOM_CODE_PATTERN.match(value):
            raise ValueError(
                "custom code may use letters, numbers, hyphen and underscore, "
                "and must be 3 to 32 characters"
            )
        return value


class ShortLinkResponse(BaseModel):
    code: str
    short_url: str
    original_url: str
    created_at: datetime
    click_count: int
    is_custom: bool
