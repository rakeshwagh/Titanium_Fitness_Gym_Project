from typing import Generic, TypeVar

from pydantic import BaseModel, Field


T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """Standard successful API response."""

    success: bool = True

    message: str

    data: T | None = None


class APIErrorResponse(BaseModel):
    """Standard API error response."""

    success: bool = False

    message: str

    error_code: str

    details: list[dict[str, str]] | dict[str, str] | None = None


class HealthResponse(BaseModel):
    """Application health response."""

    status: str = "healthy"

    application: str

    environment: str

    message: str
