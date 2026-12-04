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


def _is_public_ip(ip_str: str) -> bool:
    """Return True only if an IP string is globally routable and non-private."""
    clean_ip = ip_str.split("%", 1)[0]
    ip_obj = ipaddress.ip_address(clean_ip)
    if isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped:
        ip_obj = ip_obj.ipv4_mapped
    return (
        ip_obj.is_global
        and not ip_obj.is_private
        and not ip_obj.is_loopback
        and not ip_obj.is_link_local
        and not ip_obj.is_multicast
        and not ip_obj.is_reserved
        and not ip_obj.is_unspecified
    )


def _resolve_hostname_ips(hostname: str, port: int) -> list[str]:
    """Resolve hostname to IP strings, falling back to IPv4 if AF_UNSPEC fails."""
    try:
        entries = socket.getaddrinfo(
            hostname, port, family=socket.AF_UNSPEC, type=socket.SOCK_STREAM
        )
    except socket.gaierror:
        entries = socket.getaddrinfo(
            hostname, port, family=socket.AF_INET, type=socket.SOCK_STREAM
        )
    return [entry[4][0] for entry in entries if entry[4]]


def validate_public_url(raw_url: str) -> str:
    """Validate URL format, scheme, and ensure target resolves to public IPs only."""
    url = clean_text(raw_url).strip("<>\"'")
    if not url:
        raise InputValidationError(
            "Enter a valid public HTTP/HTTPS URL.", status_code=422
        )

    try:
        parsed = urlparse(url)
        port = parsed.port
    except ValueError as exc:
        raise InputValidationError(
            "Enter a valid public HTTP/HTTPS URL.", status_code=422
        ) from exc

    scheme = parsed.scheme.lower()
    if scheme not in {"http", "https"} or not parsed.netloc or not parsed.hostname:
        raise InputValidationError(
            "Enter a valid public HTTP/HTTPS URL.",
            status_code=422,
        )

    if parsed.username or parsed.password:
        raise InputValidationError(
            "Enter a valid public HTTP/HTTPS URL without embedded credentials.",
            status_code=422,
        )

    hostname = parsed.hostname.lower().rstrip(".")
    if not hostname:
        raise InputValidationError(
            "Enter a valid public HTTP/HTTPS URL.", status_code=422
        )

    if hostname == "localhost" or hostname.endswith((".local", ".internal", ".localhost")):
        raise InputValidationError(
            "Local or private network URLs are not allowed.",
            status_code=400,
        )

    path_ext = os.path.splitext(parsed.path.lower())[1]
    if path_ext in BLOCKED_URL_EXTENSIONS:
        raise InputValidationError(
            f"URLs pointing to '{path_ext}' files are blocked for safety.",
            status_code=400,
        )

    # Check literal IP addresses before DNS lookup
    try:
        if not _is_public_ip(hostname):
            raise InputValidationError(
                "Local or private network URLs are not allowed.",
                status_code=400,
            )
        return url
    except InputValidationError:
        raise
    except ValueError:
        pass

    # Encode internationalized domains (IDNA) and verify basic label structure
    try:
        ascii_host = hostname.encode("idna").decode("ascii")
    except UnicodeError as exc:
        raise InputValidationError(
            "Enter a valid public HTTP/HTTPS URL.", status_code=422
        ) from exc

    if "." not in ascii_host:
        raise InputValidationError(
            "Enter a valid public HTTP/HTTPS URL.", status_code=422
        )

    resolved_port = port or (443 if scheme == "https" else 80)
    try:
        ips = _resolve_hostname_ips(ascii_host, resolved_port)
    except socket.gaierror as exc:
        raise InputValidationError(
            "Domain could not be found.",
            status_code=400,
        ) from exc

    if not ips:
        raise InputValidationError(
            "Domain could not be found.",
            status_code=400,
        )

    for ip_str in ips:
        try:
            if not _is_public_ip(ip_str):
                raise InputValidationError(
                    "Local or private network URLs are not allowed.",
                    status_code=400,
                )
        except InputValidationError:
            raise
        except ValueError as exc:
            raise InputValidationError(
                "Domain could not be found.",
                status_code=400,
            ) from exc

    return url
