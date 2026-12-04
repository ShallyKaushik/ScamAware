from typing import Literal

from pydantic import BaseModel, Field, field_validator

from utils.validators import validate_text_field


class AnalyzeRequest(BaseModel):
    """Request schema for the scam analysis endpoint."""

    content: str = Field(
        ...,
        description="Suspicious text, message, email snippet, or URL to analyze.",
        examples=["Urgent! Your bank account is locked. Click http://example.com to verify."],
    )
    input_type: Literal["text", "email", "sms", "url", "other"] = Field(
        default="text",
        description="Category of the submitted content.",
    )

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        return validate_text_field(
            value,
            field_name="content",
            min_length=5,
            max_length=5000,
        )


class AnalyzeResponse(BaseModel):
    """Response schema for the scam analysis placeholder endpoint."""

    status: str
    input_type: str
    character_count: int
    risk_level: str
    summary: str
    indicators: list[str]
