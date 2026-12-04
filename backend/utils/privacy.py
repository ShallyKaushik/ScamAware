"""Privacy protection helpers to mask sensitive PII before processing."""

import re
from dataclasses import dataclass

# 1. Email addresses (must run before UPI IDs since emails contain a domain dot)
EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

# 2. UPI IDs (e.g., name@okicici, 9876543210@ybl, merchant@paytm)
UPI_ID_PATTERN = re.compile(
    r"\b[A-Za-z0-9._-]{2,}@[A-Za-z0-9]{2,}\b"
)

# 3. Phone numbers: international (+91...), formatted ((555) 123-4567), or 10-digit mobile
PHONE_PATTERNS = [
    re.compile(
        r"(?<!\w)\+\d{1,3}[\s.-]?(?:\(\d{1,4}\)[\s.-]?)?(?:\d[\s.-]?){7,12}\d(?!\d)"
    ),
    re.compile(
        r"(?<!\d)(?:\(\d{3}\)[\s.-]?|\d{3}[\s.-])\d{3}[\s.-]\d{4}(?!\d)"
    ),
    re.compile(r"(?<!\d)[6-9]\d{4}[\s-]?\d{5}(?!\d)"),
]

# 4. Bank account / card numbers: labeled accounts or 9-18 digit / grouped 4x4 numbers
LABELED_ACCOUNT_PATTERN = re.compile(
    r"(?i)(\b(?:a/c|ac|acct|account)(?:\s*(?:no\.?|number|#|:|-))*\s*)(?:x+|\*+)?\d[\d\s-]{4,18}\d\b"
)
GROUPED_ACCOUNT_PATTERN = re.compile(
    r"(?<!\d)\d{4}[\s-]\d{4}[\s-]\d{4}(?:[\s-]\d{4})?(?!\d)"
)
LONG_ACCOUNT_PATTERN = re.compile(r"(?<!\d)\d{9,18}(?!\d)")


@dataclass
class MaskingResult:
    """Masked text along with the categories of sensitive data redacted."""

    masked_text: str
    masked_categories: list[str]


def mask_sensitive_data(text: str) -> MaskingResult:
    """Mask emails, UPI IDs, phone numbers, and account numbers in text."""
    masked = text
    categories: list[str] = []

    masked, email_count = EMAIL_PATTERN.subn("[EMAIL]", masked)
    if email_count > 0:
        categories.append("email")

    masked, upi_count = UPI_ID_PATTERN.subn("[UPI_ID]", masked)
    if upi_count > 0:
        categories.append("upi_id")

    phone_count = 0
    for pattern in PHONE_PATTERNS:
        masked, count = pattern.subn("[PHONE]", masked)
        phone_count += count
    if phone_count > 0:
        categories.append("phone")

    account_count = 0
    masked, count = LABELED_ACCOUNT_PATTERN.subn(r"\1[ACCOUNT_NUMBER]", masked)
    account_count += count
    masked, count = GROUPED_ACCOUNT_PATTERN.subn("[ACCOUNT_NUMBER]", masked)
    account_count += count
    masked, count = LONG_ACCOUNT_PATTERN.subn("[ACCOUNT_NUMBER]", masked)
    account_count += count
    if account_count > 0:
        categories.append("account_number")

    return MaskingResult(masked_text=masked, masked_categories=categories)
