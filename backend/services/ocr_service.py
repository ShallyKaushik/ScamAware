"""OCR service using Pillow and Tesseract to extract English/Hindi text from images."""

import os
import shutil
from io import BytesIO

import pytesseract
from PIL import Image, UnidentifiedImageError
from pytesseract import TesseractError, TesseractNotFoundError

from utils.validators import InputValidationError, clean_text


class OCRUnavailableError(RuntimeError):
    """Raised when the Tesseract OCR binary cannot be located."""


def _resolve_tesseract_cmd() -> str:
    """Locate the Tesseract executable via TESSERACT_CMD env var, PATH, or Linux paths."""
    env_cmd = (os.getenv("TESSERACT_CMD") or "").strip()
    if env_cmd and os.path.isfile(env_cmd):
        return env_cmd

    which_cmd = shutil.which("tesseract")
    if which_cmd:
        return which_cmd

    for linux_path in ("/usr/bin/tesseract", "/usr/local/bin/tesseract"):
        if os.path.isfile(linux_path):
            return linux_path

    raise OCRUnavailableError(
        "Tesseract OCR is not installed or not found on PATH. "
        "Install tesseract-ocr or set the TESSERACT_CMD environment variable."
    )


def _resolve_ocr_languages() -> str:
    """Choose configured OCR languages, preferring eng+hin when Hindi data exists."""
    configured = (os.getenv("OCR_LANGUAGES") or "").strip()
    if configured:
        return configured

    try:
        installed = set(pytesseract.get_languages(config=""))
        if "hin" in installed and "eng" in installed:
            return "eng+hin"
        if "hin" in installed:
            return "hin"
    except TesseractError:
        pass
    return "eng"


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
    ocr_lang = _resolve_ocr_languages()

    try:
        with Image.open(BytesIO(image_bytes)) as img:
            image_format = img.format or "unknown"
            width, height = img.size
            rgb_image = img.convert("RGB")
            raw_text = pytesseract.image_to_string(rgb_image, lang=ocr_lang)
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
        "ocr_languages": ocr_lang,
    }
    return extracted, metadata
