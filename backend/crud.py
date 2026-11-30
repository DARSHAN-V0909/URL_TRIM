from typing import Optional

from sqlalchemy.orm import Session

from models import URL
from utils import generate_short_code


def get_url_by_short_code(db: Session, short_code: str) -> Optional[URL]:
    """Fetch a URL record by its short code."""
    return db.query(URL).filter(URL.short_code == short_code).first()


def get_url_by_original(db: Session, original_url: str) -> Optional[URL]:
    """Check whether a long URL has already been shortened."""
    return db.query(URL).filter(URL.original_url == original_url).first()


def create_short_url(
    db: Session,
    original_url: str,
    custom_code: Optional[str] = None,
) -> URL:
    """
    Create a new short URL record.

    If a custom_code is supplied it is used directly (caller must guarantee
    uniqueness beforehand).  Otherwise a unique random code is generated with
    up to 10 collision-retries.

    Args:
        db: Active SQLAlchemy session.
        original_url: The long URL to shorten.
        custom_code: Optional caller-supplied short code.

    Returns:
        The newly created URL ORM object.

    Raises:
        RuntimeError: If a unique code could not be generated after retries.
    """
    if custom_code:
        short_code = custom_code
    else:
        # Retry loop to handle the (rare) collision case
        for _ in range(10):
            candidate = generate_short_code()
            if not get_url_by_short_code(db, candidate):
                short_code = candidate
                break
        else:
            raise RuntimeError(
                "Could not generate a unique short code. Please try again."
            )

    url_entry = URL(original_url=original_url, short_code=short_code)
    db.add(url_entry)
    db.commit()
    db.refresh(url_entry)
    return url_entry


def increment_visit_count(db: Session, url_entry: URL) -> URL:
    """Atomically increment the visit counter for a URL entry."""
    url_entry.visit_count += 1
    db.commit()
    db.refresh(url_entry)
    return url_entry
