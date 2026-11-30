from datetime import datetime
from typing import Optional

from pydantic import BaseModel, HttpUrl, field_validator


class ShortenRequest(BaseModel):
    """Request body for creating a short URL."""
    url: str
    custom_code: Optional[str] = None

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        if not v.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        if len(v) > 2048:
            raise ValueError("URL must not exceed 2048 characters")
        return v

    @field_validator("custom_code")
    @classmethod
    def validate_custom_code(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if not v.isalnum() or len(v) < 3 or len(v) > 20:
            raise ValueError(
                "Custom code must be alphanumeric and between 3–20 characters"
            )
        return v


class ShortenResponse(BaseModel):
    """Response body after creating a short URL."""
    short_code: str
    short_url: str
    original_url: str
    created_at: datetime

    model_config = {"from_attributes": True}


class StatsResponse(BaseModel):
    """Response body for URL statistics."""
    short_code: str
    original_url: str
    visit_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ErrorResponse(BaseModel):
    """Generic error response body."""
    detail: str
