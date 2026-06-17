"""HTTP endpoints.

This layer stays thin: validate, call into the shortener, translate domain
errors into clean HTTP responses. No business rules live here.
"""
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from . import shortener
from .config import settings
from .database import get_db
from .models import ShortLink
from .rate_limit import rate_limit_dependency
from .schemas import ShortenRequest, ShortLinkResponse

router = APIRouter()


def _build_short_url(request: Request, code: str) -> str:
    base = settings.base_url or str(request.base_url)
    return f"{base.rstrip('/')}/{code}"


def _to_response(link: ShortLink, request: Request) -> ShortLinkResponse:
    return ShortLinkResponse(
        code=link.code,
        short_url=_build_short_url(request, link.code),
        original_url=link.original_url,
        created_at=link.created_at,
        click_count=link.click_count,
        is_custom=link.is_custom,
    )


@router.post(
    "/shorten",
    response_model=ShortLinkResponse,
    tags=["links"],
    dependencies=[Depends(rate_limit_dependency)],
)
def shorten(
    payload: ShortenRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> ShortLinkResponse:
    try:
        link, created = shortener.create_short_link(
            db,
            url=str(payload.url),
            custom_code=payload.custom_code,
            code_length=settings.short_code_length,
        )
    except shortener.ReservedCode:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="That code is reserved. Please pick another.",
        )
    except shortener.CodeAlreadyExists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="That custom code is already taken.",
        )
    except shortener.CodeGenerationError:
        # Practically unreachable until the keyspace is nearly full.
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not allocate a short code right now. Please retry.",
        )

    response.status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
    return _to_response(link, request)


@router.get("/api/info/{code}", response_model=ShortLinkResponse, tags=["links"])
def info(code: str, request: Request, db: Session = Depends(get_db)) -> ShortLinkResponse:
    link = shortener.get_by_code(db, code)
    if link is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No link found for that code.",
        )
    return _to_response(link, request)


@router.get("/{code}", tags=["links"])
def redirect(code: str, db: Session = Depends(get_db)) -> RedirectResponse:
    link = shortener.get_by_code(db, code)
    if link is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No link found for that code.",
        )
    # 302 (not 301) so browsers don't cache the redirect and every click is
    # counted. See the README for the tradeoff at very high read volume.
    shortener.register_click(db, code)
    return RedirectResponse(
        url=link.original_url, status_code=status.HTTP_302_FOUND
    )
