"""Pydantic request and response schemas for multilingual awareness content."""

from typing import Literal, Union

from pydantic import BaseModel, Field, field_validator, model_validator

from models.analyze import ScamAnalysisResult


def normalize_language(value: str) -> Literal["en", "hi"]:
    """Normalize accepted English/Hindi language labels to 'en' or 'hi'."""
    cleaned = value.strip().lower()
    mapping: dict[str, Literal["en", "hi"]] = {
        "en": "en",
        "english": "en",
        "hi": "hi",
        "hindi": "hi",
    }
    if cleaned not in mapping:
        raise ValueError("Unsupported language. Choose 'en' (English) or 'hi' (Hindi).")
    return mapping[cleaned]


class CarouselSlide(BaseModel):
    """Single Instagram carousel slide (strictly under 12 words)."""

    slide_number: int = Field(..., ge=1, le=8)
    text: str = Field(..., min_length=2, description="Concise slide copy under 12 words.")

    @field_validator("text")
    @classmethod
    def validate_word_count(cls, value: str) -> str:
        cleaned = " ".join(value.split())
        if not cleaned:
            raise ValueError("Slide text cannot be empty.")
        if len(cleaned.split()) >= 12:
            raise ValueError("Each carousel slide must be strictly under 12 words.")
        return cleaned


class CarouselContent(BaseModel):
    """Structured Instagram carousel content (5-8 slides)."""

    format: Literal["carousel"] = "carousel"
    scam_category: str = ""
    slides: list[CarouselSlide] = Field(..., min_length=5, max_length=8)
    official_guidance: str = Field(..., min_length=10)
    branding: str = Field(..., min_length=3)

    @field_validator("branding")
    @classmethod
    def validate_branding(cls, value: str) -> str:
        if "enfoldai" not in value.lower():
            raise ValueError("Branding must include EnfoldAI.")
        return value.strip()


class PosterContent(BaseModel):
    """Structured static awareness poster content."""

    format: Literal["poster"] = "poster"
    scam_category: str = ""
    headline: str = Field(..., min_length=5)
    warning_signs: list[str] = Field(..., min_length=2, max_length=6)
    safety_action: str = Field(..., min_length=5)
    official_guidance: str = Field(..., min_length=10)
    branding: str = Field(..., min_length=3)

    @field_validator("branding")
    @classmethod
    def validate_branding(cls, value: str) -> str:
        if "enfoldai" not in value.lower():
            raise ValueError("Branding must include EnfoldAI.")
        return value.strip()


class ReelScene(BaseModel):
    """Single scene in a 15-45 second reel script."""

    scene_number: int = Field(..., ge=1, le=6)
    duration_seconds: int = Field(..., ge=2, le=15)
    visual_cue: str = Field(..., min_length=3)
    voiceover: str = Field(..., min_length=3)
    caption: str = Field(..., min_length=3)


class ReelContent(BaseModel):
    """Structured short video reel script (15-45s, 5-6 scenes)."""

    format: Literal["reel"] = "reel"
    scam_category: str = ""
    duration_seconds: int = Field(..., ge=15, le=45)
    opening_hook: str = Field(..., min_length=5)
    scenes: list[ReelScene] = Field(..., min_length=5, max_length=6)
    official_guidance: str = Field(..., min_length=10)
    branding: str = Field(..., min_length=3)

    @model_validator(mode="after")
    def validate_scene_durations(self) -> "ReelContent":
        total = sum(scene.duration_seconds for scene in self.scenes)
        if not (15 <= total <= 45):
            raise ValueError(
                f"Total scene duration ({total}s) must be between 15 and 45 seconds."
            )
        return self

    @field_validator("branding")
    @classmethod
    def validate_branding(cls, value: str) -> str:
        if "enfoldai" not in value.lower():
            raise ValueError("Branding must include EnfoldAI.")
        return value.strip()


GeneratedContent = Union[CarouselContent, PosterContent, ReelContent]


class GenerateRequest(BaseModel):
    """Request schema for generating multilingual scam awareness content."""

    analysis: ScamAnalysisResult = Field(
        ...,
        description="Scam analysis result returned by /api/analyze.",
    )
    language: str = Field(
        default="en",
        description="Target language: 'en' (English) or 'hi' (Hindi).",
        examples=["en", "hi"],
    )
    format: Literal["carousel", "poster", "reel"] = Field(
        ...,
        description="Requested awareness format: 'carousel', 'poster', or 'reel'.",
    )

    @field_validator("language")
    @classmethod
    def validate_language(cls, value: str) -> Literal["en", "hi"]:
        return normalize_language(value)


class GenerateResponse(BaseModel):
    """Response schema for generated awareness content."""

    status: Literal["completed", "fallback"]
    generation_source: Literal["gemini", "rule_based_fallback"]
    fallback_reason: str | None = None
    language: Literal["en", "hi"]
    format: Literal["carousel", "poster", "reel"]
    content: GeneratedContent
