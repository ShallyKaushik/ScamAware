"""Instagram carousel generator (5-8 slides, strictly under 12 words per slide)."""

from typing import Literal

from models.analyze import ScamAnalysisResult
from models.generate import CarouselContent, CarouselSlide
from services.formats.common import (
    BRANDING_TEXT,
    VERIFIED_GUIDANCE,
    build_analysis_context,
    clamp_words,
)
from services.gemini_service import call_gemini_structured

CAROUSEL_SYSTEM_INSTRUCTION = (
    "You are an educational scam-awareness creator for ScamAware by EnfoldAI. "
    "Generate an Instagram carousel in the requested language. "
    "Strict rules: "
    "1) Provide 5 to 8 slides numbered 1..N. "
    "2) EVERY slide's 'text' MUST be strictly under 12 words (aim for 5 to 8 words max, "
    "counting every word/particle including Hindi matras/words). Never exceed 10 words. "
    "3) End the final slide with verified reporting guidance (1930, cybercrime.gov.in, "
    "or Chakshu on Sanchar Saathi) and EnfoldAI branding while staying under 10 words. "
    "4) In 'official_guidance', include only verified resources: 1930, cybercrime.gov.in, "
    "and Chakshu on Sanchar Saathi where relevant. Never invent numbers or URLs. "
    "5) Include EnfoldAI in 'branding'."
)


def _build_fallback_carousel(
    analysis: ScamAnalysisResult,
    language: Literal["en", "hi"],
) -> CarouselContent:
    """Create a 6-slide fallback carousel strictly under 12 words per slide."""
    if language == "hi":
        raw_slides = [
            f"{analysis.scam_category} स्कैम से सावधान रहें!",
            "अनजान लिंक और ऑफर पर तुरंत भरोसा न करें।",
            "पैसे, फीस या OTP मांगना बड़ा खतरा है।",
            "दबाव या जल्दी करने के संदेशों से बचें।",
            "हमेशा आधिकारिक ऐप या वेबसाइट से जांच करें।",
            "शिकायत: 1930, cybercrime.gov.in, Chakshu | EnfoldAI",
        ]
    else:
        raw_slides = [
            f"{analysis.scam_category} Alert: Stay Safe!",
            "Pause before trusting urgent or unexpected messages.",
            "Red flag: Upfront fees, links, or OTP requests.",
            "Never share PINs, passwords, or bank details.",
            "Verify claims directly on official apps or sites.",
            "Report: 1930, cybercrime.gov.in, Chakshu | EnfoldAI",
        ]

    slides = [
        CarouselSlide(slide_number=idx, text=clamp_words(text, max_words=11))
        for idx, text in enumerate(raw_slides, start=1)
    ]

    return CarouselContent(
        scam_category=analysis.scam_category,
        slides=slides,
        official_guidance=VERIFIED_GUIDANCE[language],
        branding=BRANDING_TEXT[language],
    )


async def generate_carousel(
    analysis: ScamAnalysisResult,
    language: Literal["en", "hi"],
) -> tuple[CarouselContent, Literal["gemini", "rule_based_fallback"], str | None]:
    """Generate a 5-8 slide Instagram carousel using Gemini with fallback."""
    prompt = (
        "Create an Instagram carousel awareness post from this scam analysis.\n"
        "Slide 1 must be an attention-grabbing hook. Middle slides cover one key idea each. "
        "Final slide focuses on what to do next.\n"
        "CRITICAL: Write 5-8 very short slides, 5 to 8 words per slide (strictly under 12 words).\n\n"
        f"{build_analysis_context(analysis, language)}"
    )

    result, reason = await call_gemini_structured(
        prompt=prompt,
        system_instruction=CAROUSEL_SYSTEM_INSTRUCTION,
        response_schema=CarouselContent,
        temperature=0.3,
    )
    if result is not None:
        result.scam_category = analysis.scam_category
        return result, "gemini", None

    return _build_fallback_carousel(analysis, language), "rule_based_fallback", reason
