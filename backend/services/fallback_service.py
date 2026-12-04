"""Rule-based fallback scam analyzer used when Gemini is unavailable."""

from models.analyze import ScamAnalysisResult

CATEGORY_RULES: list[tuple[str, tuple[str, ...], str]] = [
    (
        "Fake Job Offer",
        (
            "part-time job",
            "work from home",
            "daily income",
            "earn per day",
            "registration fee",
            "joining fee",
            "task-based",
            "hr team",
            "selected for job",
        ),
        "Promotes easy/part-time job offers or asks for upfront registration fees.",
    ),
    (
        "UPI / Payment Fraud",
        (
            "[upi_id]",
            "upi",
            "scan qr",
            "collect request",
            "processing fee",
            "pay rs",
            "send money",
            "transfer to account",
            "[account_number]",
            "cashback",
        ),
        "Requests money transfer, upfront fees, UPI payment, or bank account details.",
    ),
    (
        "Phishing",
        (
            "account is locked",
            "account suspended",
            "verify your account",
            "update kyc",
            "kyc update",
            "click here",
            "click the link",
            "verify now",
            "otp",
            "cvv",
            "pin",
            "password",
        ),
        "Attempts to obtain sensitive credentials or urges clicking a verification link.",
    ),
    (
        "Lottery / Prize Scam",
        (
            "congratulations",
            "you won",
            "lottery",
            "lucky draw",
            "claim your prize",
            "claim your reward",
            "jackpot",
        ),
        "Claims unexpected prizes, lottery winnings, or rewards.",
    ),
    (
        "Impersonation",
        (
            "income tax",
            "customs",
            "legal action",
            "arrest warrant",
            "fedex",
            "parcel",
            "bank manager",
            "customer care",
        ),
        "Impersonates authority figures, delivery services, or financial institutions.",
    ),
]

URGENCY_TERMS = (
    "urgent",
    "immediately",
    "within 24 hours",
    "act now",
    "last warning",
    "expire",
    "suspended",
    "blocked",
)

LINK_TERMS = ("http://", "https://", "bit.ly", "tinyurl", "click")


def run_rule_based_fallback(
    masked_text: str,
    input_type: str,
    reason: str,
) -> ScamAnalysisResult:
    """Perform keyword-based scam risk analysis when Gemini cannot be reached."""
    lowered = masked_text.lower()
    indicators: list[str] = []
    matched_categories: list[tuple[str, int]] = []

    for category, keywords, description in CATEGORY_RULES:
        hits = [kw for kw in keywords if kw in lowered]
        if hits:
            matched_categories.append((category, len(hits)))
            indicators.append(description)

    if any(term in lowered for term in URGENCY_TERMS):
        indicators.append("Uses high urgency or threat-based language to pressure quick action.")

    if any(term in lowered for term in LINK_TERMS):
        indicators.append("Contains external link references or prompts to open a link.")

    if "[phone]" in lowered or "[email]" in lowered:
        indicators.append("Includes direct contact details for follow-up.")

    if matched_categories:
        scam_category = max(matched_categories, key=lambda item: item[1])[0]
    elif input_type == "url":
        scam_category = "Informational / Web Article"
    else:
        scam_category = "Low Risk / Unclassified"

    signal_count = len(indicators)
    if signal_count >= 3 or (matched_categories and signal_count >= 2):
        risk_level = "High"
    elif signal_count >= 1:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    if risk_level == "High":
        explanation = (
            f"Rule-based fallback flagged multiple high-risk {scam_category.lower()} "
            f"signals ({reason}). Treat this content as potentially fraudulent."
        )
        recommended_actions = [
            "Do not send money, pay fees, or approve payment requests.",
            "Do not click unverified links or download attachments.",
            "Never share OTPs, PINs, passwords, or bank account details.",
            "Verify any claim directly through an official app or website you open yourself.",
        ]
    elif risk_level == "Medium":
        explanation = (
            f"Rule-based fallback detected some cautionary cues ({reason}). "
            "Verify the sender and context before taking any action."
        )
        recommended_actions = [
            "Pause and verify the sender through a trusted, independent channel.",
            "Avoid sharing personal, financial, or login information.",
            "Do not rush into decisions based on urgent messaging.",
        ]
    else:
        explanation = (
            f"Rule-based fallback found no obvious scam patterns ({reason}). "
            "Remain cautious if the source is unfamiliar."
        )
        recommended_actions = [
            "Continue to verify unfamiliar senders or links before interacting.",
            "Avoid sharing sensitive personal or financial details unexpectedly.",
        ]

    return ScamAnalysisResult(
        scam_category=scam_category,
        risk_level=risk_level,
        indicators=indicators,
        explanation=explanation,
        recommended_actions=recommended_actions,
    )
