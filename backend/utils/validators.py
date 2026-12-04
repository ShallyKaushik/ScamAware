"""Helper utilities for input cleaning and validation."""


def clean_text(value: str) -> str:
    """Trim leading and trailing whitespace from a string."""
    return value.strip()


def validate_text_field(
    value: str,
    field_name: str,
    min_length: int = 1,
    max_length: int = 5000,
) -> str:
    """Clean a text value and verify it is non-empty and within length limits."""
    cleaned = clean_text(value)
    if not cleaned:
        raise ValueError(f"{field_name} cannot be empty or whitespace only.")
    if len(cleaned) < min_length:
        raise ValueError(
            f"{field_name} must be at least {min_length} characters long."
        )
    if len(cleaned) > max_length:
        raise ValueError(
            f"{field_name} must not exceed {max_length} characters."
        )
    return cleaned
