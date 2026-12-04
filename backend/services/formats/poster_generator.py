"""Static awareness poster generator (headline, warning signs, safety action)."""

from typing import Literal

from models.analyze import ScamAnalysisResult
from models.generate import PosterContent
from services.formats.common import (
    BRANDING_TEXT,
    VERIFIED_GUIDANCE,
    build_analysis_context,
)
from services.gemini_service import call_gemini_structured

POSTER_SYSTEM_INSTRUCTION = (
    "You are an educational scam-awareness designer for ScamAware by EnfoldAI. "
    "Generate static awareness poster copy in the requested language. "
    "Include: a strong 'headline', 3 to 5 clear 'warning_signs', one clear "
    "'safety_action', 'official_guidance' using ONLY verified resources (1930, "
    "cybercrime.gov.in, and Chakshu on Sanchar Saathi where relevant), and "
    "'branding' containing EnfoldAI. Never invent phone numbers or URLs."
)


def _build_fallback_poster(
    analysis: ScamAnalysisResult,
    language: Literal["en", "hi"],
) -> PosterContent:
    """Create a structured static poster fallback in English or Hindi."""
    if language == "hi":
        return PosterContent(
            scam_category=analysis.scam_category,
            headline=f"सावधान! {analysis.scam_category} का खतरा ({analysis.risk_level} जोखिम)",
            warning_signs=[
                "तुरंत पैसे, फीस या UPI ट्रांसफर की मांग करना।",
                "OTP, PIN, पासवर्ड या बैंक विवरण पूछना।",
                "असली जैसा दिखने वाला नकली लिंक या जल्दी करने का दबाव।",
            ],
            safety_action="किसी भी लिंक पर क्लिक न करें, पैसे न भेजें और आधिकारिक स्रोत से पुष्टि करें।",
            official_guidance=VERIFIED_GUIDANCE["hi"],
            branding=BRANDING_TEXT["hi"],
        )

    signs = analysis.indicators[:4] if analysis.indicators else [
        "Urgent pressure to act immediately.",
        "Requests for upfront fees, UPI transfers, or sensitive details.",
        "Unverified links or unsolicited claims.",
    ]
    action = (
        analysis.recommended_actions[0]
        if analysis.recommended_actions
        else "Stop, do not pay or share details, and verify through an official channel."
    )
    return PosterContent(
        scam_category=analysis.scam_category,
        headline=f"Scam Alert: Watch Out for {analysis.scam_category} ({analysis.risk_level} Risk)",
        warning_signs=signs if len(signs) >= 2 else signs + ["Verify unexpected requests independently."],
        safety_action=action,
        official_guidance=VERIFIED_GUIDANCE["en"],
        branding=BRANDING_TEXT["en"],
    )


async def generate_poster(
    analysis: ScamAnalysisResult,
    language: Literal["en", "hi"],
) -> tuple[PosterContent, Literal["gemini", "rule_based_fallback"], str | None]:
    """Generate static awareness poster content using Gemini with fallback."""
    prompt = (
        "Create static awareness poster copy from this scam analysis.\n\n"
        f"{build_analysis_context(analysis, language)}"
    )

    result, reason = await call_gemini_structured(
        prompt=prompt,
        system_instruction=POSTER_SYSTEM_INSTRUCTION,
        response_schema=PosterContent,
        temperature=0.3,
    )
    if result is not None:
        result.scam_category = analysis.scam_category
        return result, "gemini", None

    return _build_fallback_poster(analysis, language), "rule_based_fallback", reason
