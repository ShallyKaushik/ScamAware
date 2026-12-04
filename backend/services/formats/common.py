"""Shared prompts, verified guidance, and branding helpers for content formats."""

from typing import Literal

from models.analyze import ScamAnalysisResult

LANGUAGE_NAMES: dict[Literal["en", "hi"], str] = {
    "en": "English",
    "hi": "Hindi (Devanagari script)",
}

VERIFIED_GUIDANCE: dict[Literal["en", "hi"], str] = {
    "en": (
        "For cyber or financial fraud, call 1930 or report at cybercrime.gov.in. "
        "Report suspicious calls, SMS, or WhatsApp messages on Chakshu via Sanchar Saathi."
    ),
    "hi": (
        "साइबर या वित्तीय धोखाधड़ी के लिए 1930 पर कॉल करें या cybercrime.gov.in पर रिपोर्ट करें। "
        "संदिग्ध कॉल, SMS या WhatsApp की शिकायत संचार साथी (Sanchar Saathi) पर चक्षु (Chakshu) के जरिए करें।"
    ),
}

BRANDING_TEXT: dict[Literal["en", "hi"], str] = {
    "en": "ScamAware by EnfoldAI",
    "hi": "EnfoldAI द्वारा ScamAware",
}


def build_analysis_context(
    analysis: ScamAnalysisResult,
    language: Literal["en", "hi"],
) -> str:
    """Format scam analysis details into a concise prompt context."""
    lang_label = LANGUAGE_NAMES[language]
    indicators = "; ".join(analysis.indicators) if analysis.indicators else "None listed"
    actions = (
        "; ".join(analysis.recommended_actions)
        if analysis.recommended_actions
        else "Verify independently before taking action"
    )
    return (
        f"Target output language: {lang_label}\n"
        f"Scam Category: {analysis.scam_category}\n"
        f"Risk Level: {analysis.risk_level}\n"
        f"Suspicious Indicators: {indicators}\n"
        f"Explanation: {analysis.explanation}\n"
        f"Recommended Safe Actions: {actions}\n"
        f"Required Branding: {BRANDING_TEXT[language]}\n"
        f"Verified Official Guidance (use ONLY these verified details): "
        f"{VERIFIED_GUIDANCE[language]}"
    )


def clamp_words(text: str, max_words: int = 11) -> str:
    """Ensure a string stays within a strict maximum word count."""
    words = text.split()
    if len(words) <= max_words:
        return " ".join(words)
    return " ".join(words[:max_words])
