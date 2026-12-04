from typing import Literal

from pydantic import BaseModel, Field, field_validator

from utils.validators import validate_text_field


class GenerateRequest(BaseModel):
    """Request schema for the awareness content generation endpoint."""

    topic: str = Field(
        ...,
        description="Scam topic or scenario to generate awareness material for.",
        examples=["phishing emails"],
    )
    format: Literal["post", "poster", "tip", "summary"] = Field(
        default="post",
        description="Desired output format for the awareness content.",
    )
    target_audience: str = Field(
        default="general",
        description="Intended audience for the awareness content.",
        examples=["students", "seniors", "general"],
    )

    @field_validator("topic")
    @classmethod
    def validate_topic(cls, value: str) -> str:
        return validate_text_field(
            value,
            field_name="topic",
            min_length=3,
            max_length=300,
        )

    @field_validator("target_audience")
    @classmethod
    def validate_target_audience(cls, value: str) -> str:
        return validate_text_field(
            value,
            field_name="target_audience",
            min_length=2,
            max_length=100,
        )


class GenerateResponse(BaseModel):
    """Response schema for the awareness content placeholder endpoint."""

    status: str
    topic: str
    format: str
    target_audience: str
    content: str
