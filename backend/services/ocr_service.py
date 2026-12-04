"""OCR service using Pillow and Tesseract to extract text from images."""

import os
import shutil
from io import BytesIO

import pytesseract
from PIL import Image, UnidentifiedImageError
from pytesseract import TesseractNotFoundError

from utils.validators import InputValidationError, clean_text


class OCRUnavailableError(RuntimeError):
    """Raised when the Tesseract OCR binary cannot be located."""


def _resolve_tesseract_cmd() -> str:
    """Locate the Tesseract executable from env, PATH, or standard Windows paths."""
    env_cmd = os.getenv("TESSERACT_CMD")
    if env_cmd and os.path.isfile(env_cmd):
        return env_cmd

    which_cmd = shutil.which("tesseract")
    if which_cmd:
        return which_cmd

    common_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.join(
            os.getenv("LOCALAPPDATA", ""),
            "Programs",
            "Tesseract-OCR",
            "tesseract.exe",
        ),
    ]
    for candidate in common_paths:
        if candidate and os.path.isfile(candidate):
            return candidate

    raise OCRUnavailableError(
        "Tesseract OCR is not installed or not found on PATH. "
        "Install Tesseract OCR or set the TESSERACT_CMD environment variable."
    )


def extract_text_from_image(image_bytes: bytes) -> tuple[str, dict[str, str | int]]:
    """Validate an uploaded image and extract readable text using Tesseract OCR."""
    try:
        with Image.open(BytesIO(image_bytes)) as img:
            img.verify()
    except (UnidentifiedImageError, OSError) as exc:
        raise InputValidationError(
            "Uploaded file is not a valid or supported image.",
            status_code=400,
        ) from exc

    pytesseract.pytesseract.tesseract_cmd = _resolve_tesseract_cmd()

    try:
        with Image.open(BytesIO(image_bytes)) as img:
            image_format = img.format or "unknown"
            width, height = img.size
            rgb_image = img.convert("RGB")
            raw_text = pytesseract.image_to_string(rgb_image)
    except TesseractNotFoundError as exc:
        raise OCRUnavailableError(
            "Tesseract OCR executable could not be run."
        ) from exc

    extracted = clean_text(raw_text)
    if not extracted:
        raise InputValidationError(
            "No readable text could be extracted from the uploaded image.",
            status_code=422,
        )

    metadata: dict[str, str | int] = {
        "image_format": image_format,
        "width": width,
        "height": height,
    }
    return extracted, metadata
