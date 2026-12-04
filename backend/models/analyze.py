from typing import Any, Literal

from pydantic import BaseModel


class AnalyzeResponse(BaseModel):
    """Response schema for input processing and placeholder scam analysis."""

    status: str
    input_type: Literal["text", "image", "url"]
    processed_text: str
    character_count: int
    privacy_masked: bool
    masked_fields: list[str]
    source_metadata: dict[str, Any]
    risk_level: str
    summary: str
    indicators: list[str]
