"""Helper utilities for input cleaning and validation."""

import ipaddress
import os
import socket
from urllib.parse import urlparse

ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"}
ALLOWED_IMAGE_MIME_TYPES = {
    "image/png",
    "image/jpeg",
    "image/jpg",
    "image/webp",
    "image/bmp",
    "image/tiff",
}
MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

BLOCKED_URL_EXTENSIONS = {
    ".exe",
    ".msi",
    ".bat",
    ".cmd",
    ".sh",
    ".ps1",
    ".dll",
    ".scr",
    ".apk",
    ".zip",
    ".rar",
    ".7z",
    ".tar",
    ".gz",
    ".iso",
    ".dmg",
}


class InputValidationError(ValueError):
    """Raised when user-supplied text, file, or URL fails validation."""

    def __init__(self, message: str, status_code: int = 422) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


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


def validate_image_metadata(
    filename: str | None,
    content_type: str | None,
    size_bytes: int,
) -> None:
    """Validate uploaded image extension, MIME type, and file size."""
    if size_bytes <= 0:
        raise InputValidationError("Uploaded image file is empty.", status_code=400)

    if size_bytes > MAX_IMAGE_SIZE_BYTES:
        max_mb = MAX_IMAGE_SIZE_BYTES // (1024 * 1024)
        raise InputValidationError(
            f"Image file exceeds the maximum allowed size of {max_mb} MB.",
            status_code=413,
        )

    ext = os.path.splitext((filename or "").lower())[1]
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_IMAGE_EXTENSIONS))
        raise InputValidationError(
            f"Unsupported image file extension '{ext or 'none'}'. Allowed: {allowed}.",
            status_code=400,
        )

    if content_type and content_type.lower() not in ALLOWED_IMAGE_MIME_TYPES:
        raise InputValidationError(
            f"Unsupported image MIME type '{content_type}'.",
            status_code=400,
        )


def validate_public_url(raw_url: str) -> str:
    """Validate URL format, scheme, and ensure target resolves to a public IP."""
    url = clean_text(raw_url)
    if not url:
        raise InputValidationError("url cannot be empty.", status_code=422)

    parsed = urlparse(url)
    if parsed.scheme.lower() not in {"http", "https"}:
        raise InputValidationError(
            "Only http and https URLs are allowed.",
            status_code=422,
        )

    if not parsed.netloc or not parsed.hostname:
        raise InputValidationError("Invalid URL format.", status_code=422)

    if parsed.username or parsed.password:
        raise InputValidationError(
            "URLs with embedded credentials are not allowed.",
            status_code=422,
        )

    hostname = parsed.hostname.lower()
    if hostname == "localhost" or hostname.endswith((".local", ".internal")):
        raise InputValidationError(
            "Local or internal hostnames are not allowed.",
            status_code=400,
        )

    path_ext = os.path.splitext(parsed.path.lower())[1]
    if path_ext in BLOCKED_URL_EXTENSIONS:
        raise InputValidationError(
            f"URLs pointing to '{path_ext}' files are blocked for safety.",
            status_code=400,
        )

    try:
        addr_info = socket.getaddrinfo(hostname, None)
    except socket.gaierror as exc:
        raise InputValidationError(
            f"Could not resolve hostname '{hostname}'.",
            status_code=400,
        ) from exc

    for entry in addr_info:
        ip_str = entry[4][0]
        ip_obj = ipaddress.ip_address(ip_str)
        if not ip_obj.is_global:
            raise InputValidationError(
                "URLs resolving to private or non-public IP addresses are not allowed.",
                status_code=400,
            )

    return url
