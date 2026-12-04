from typing import Any, Literal

from pydantic import BaseModel, Field


class ScamAnalysisResult(BaseModel):
    """Structured scam analysis output returned by Gemini or the fallback analyzer."""

    scam_category: str = Field(
        ...,
        description="Short scam category such as Phishing, Fake Job Offer, UPI Fraud, Impersonation, or Low Risk / Informational.",
    )
    risk_level: Literal["Low", "Medium", "High"] = Field(
        ...,
        description="Overall risk level: Low, Medium, or High.",
    )
    indicators: list[str] = Field(
        default_factory=list,
        description="Suspicious red flags or scam indicators found in the input.",
    )
    explanation: str = Field(
        ...,
        description="Plain-language explanation of the assessment.",
    )
    recommended_actions: list[str] = Field(
        default_factory=list,
        description="General, safe practical steps the user can take.",
    )


class AnalyzeResponse(BaseModel):
    """Response schema for processed input and scam analysis."""

    status: Literal["completed", "fallback"]
    analysis_source: Literal["gemini", "rule_based_fallback"]
    fallback_reason: str | None = None
    input_type: Literal["text", "image", "url"]
    processed_text: str
    character_count: int
    privacy_masked: bool
    masked_fields: list[str]
    source_metadata: dict[str, Any]
    scam_category: str
    risk_level: Literal["Low", "Medium", "High"]
    indicators: list[str]
    explanation: str
    recommended_actions: list[str]
