"""Pydantic schemas for one-click batch generation and caching across all 6 outputs."""

from typing import Any, Literal

from pydantic import BaseModel, Field

from models.analyze import ScamAnalysisResult


class BatchGenerateRequest(BaseModel):
    """Request payload to generate and render all 6 format/language outputs."""

    analysis: ScamAnalysisResult = Field(
        ...,
        description="Scam analysis result returned by /api/analyze.",
    )
    force_regenerate: bool = Field(
        default=False,
        description="Bypass cached batch outputs and regenerate all 6 assets.",
    )


class BatchItemStatus(BaseModel):
    """Status and payload for one (format, language) combination."""

    key: str
    format: Literal["carousel", "poster", "reel"]
    language: Literal["en", "hi"]
    status: Literal["pending", "generating", "rendering", "completed", "failed"]
    generated: dict[str, Any] | None = None
    rendered: dict[str, Any] | None = None
    error: str | None = None


class BatchGenerateStatusResponse(BaseModel):
    """Live progress and cached results for a batch generation job."""

    batch_id: str
    cache_key: str
    status: Literal["running", "completed", "partial", "failed"]
    cached: bool = False
    completed_count: int
    failed_count: int
    total_count: int = 6
    items: dict[str, BatchItemStatus]
