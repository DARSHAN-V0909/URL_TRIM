import os

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

import crud, models, schemas
from database import engine, get_db

# ---------------------------------------------------------------------------
# Bootstrap
# ---------------------------------------------------------------------------

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Distributed URL Shortener",
    description="A lightweight URL shortening service built with FastAPI and SQLAlchemy.",
    version="1.0.0",
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:4200,http://127.0.0.1:4200",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/", tags=["Health"])
def root():
    """Health-check endpoint."""
    return {"status": "ok", "message": "URL Shortener is running 🚀"}


@app.post(
    "/shorten",
    response_model=schemas.ShortenResponse,
    status_code=201,
    tags=["URL"],
    summary="Create a short URL",
)
def shorten_url(
    payload: schemas.ShortenRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Accept a long URL and return a shortened version.

    - If the same long URL has already been shortened the existing record is
      returned (idempotent).
    - An optional `custom_code` field lets callers choose their own short code.
    """
    # Idempotency: return existing record for duplicate long URLs
    # (only when no custom code is requested)
    if not payload.custom_code:
        existing = crud.get_url_by_original(db, payload.url)
        if existing:
            base_url = str(request.base_url).rstrip("/")
            return schemas.ShortenResponse(
                short_code=existing.short_code,
                short_url=f"{base_url}/{existing.short_code}",
                original_url=existing.original_url,
                created_at=existing.created_at,
            )

    # Validate custom code uniqueness
    if payload.custom_code:
        conflict = crud.get_url_by_short_code(db, payload.custom_code)
        if conflict:
            raise HTTPException(
                status_code=409,
                detail=f"Short code '{payload.custom_code}' is already in use.",
            )

    try:
        url_entry = crud.create_short_url(
            db=db,
            original_url=payload.url,
            custom_code=payload.custom_code,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    base_url = str(request.base_url).rstrip("/")
    return schemas.ShortenResponse(
        short_code=url_entry.short_code,
        short_url=f"{base_url}/{url_entry.short_code}",
        original_url=url_entry.original_url,
        created_at=url_entry.created_at,
    )


@app.get(
    "/stats/{short_code}",
    response_model=schemas.StatsResponse,
    tags=["URL"],
    summary="Get statistics for a short URL",
)
def get_stats(short_code: str, db: Session = Depends(get_db)):
    """
    Return the original URL and visit count for a given short code.

    **Note:** This route must be declared *before* the catch-all redirect
    route so that `/stats/{short_code}` is matched first.
    """
    url_entry = crud.get_url_by_short_code(db, short_code)
    if not url_entry:
        raise HTTPException(
            status_code=404,
            detail=f"Short code '{short_code}' not found.",
        )
    return url_entry


@app.get(
    "/{short_code}",
    tags=["URL"],
    summary="Redirect to the original URL",
    response_class=RedirectResponse,
)
def redirect_to_original(short_code: str, db: Session = Depends(get_db)):
    """
    Resolve a short code and perform an HTTP 307 redirect to the original URL.
    Increments the visit counter on every successful redirect.
    """
    url_entry = crud.get_url_by_short_code(db, short_code)
    if not url_entry:
        raise HTTPException(
            status_code=404,
            detail=f"Short code '{short_code}' not found.",
        )

    crud.increment_visit_count(db, url_entry)
    return RedirectResponse(url=url_entry.original_url, status_code=307)
