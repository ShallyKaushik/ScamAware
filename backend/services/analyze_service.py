"""Service coordinating text, image OCR, URL processing, and Gemini analysis."""

from typing import Any, Literal

from fastapi import UploadFile

from models.analyze import AnalyzeResponse
from services.gemini_service import analyze_with_gemini
from services.ocr_service import extract_text_from_image
from services.url_service import fetch_article_text
from utils.privacy import mask_sensitive_data
from utils.validators import (
    MAX_IMAGE_SIZE_BYTES,
    InputValidationError,
    validate_image_metadata,
    validate_text_field,
)


async def _process_text_input(text: str | None) -> tuple[str, dict[str, Any]]:
    """Validate direct text input."""
    if text is None:
        raise InputValidationError(
            "For 'text' input_type, the 'text' field is required.",
            status_code=422,
        )
    try:
        cleaned = validate_text_field(
            text,
            field_name="text",
            min_length=5,
            max_length=10000,
        )
    except ValueError as exc:
        raise InputValidationError(str(exc), status_code=422) from exc

    return cleaned, {"source": "direct_text"}


async def _process_image_input(file: UploadFile | None) -> tuple[str, dict[str, Any]]:
    """Validate uploaded image and extract text using Tesseract OCR."""
    if file is None or not file.filename:
        raise InputValidationError(
            "For 'image' input_type, an image 'file' upload is required.",
            status_code=422,
        )

    image_bytes = await file.read(MAX_IMAGE_SIZE_BYTES + 1)
    validate_image_metadata(
        filename=file.filename,
        content_type=file.content_type,
        size_bytes=len(image_bytes),
    )

    extracted, ocr_meta = extract_text_from_image(image_bytes)
    metadata: dict[str, Any] = {"filename": file.filename, **ocr_meta}
    return extracted, metadata


async def _process_url_input(url: str | None) -> tuple[str, dict[str, Any]]:
    """Validate URL safety and extract readable article text."""
    if url is None or not url.strip():
        raise InputValidationError(
            "For 'url' input_type, the 'url' field is required.",
            status_code=422,
        )
    return await fetch_article_text(url)


async def analyze_input(
    input_type: Literal["text", "image", "url"],
    text: str | None = None,
    url: str | None = None,
    file: UploadFile | None = None,
) -> AnalyzeResponse:
    """Process input, mask PII, and analyze with Gemini (or rule-based fallback)."""
    if input_type == "text":
        raw_text, source_metadata = await _process_text_input(text)
    elif input_type == "image":
        raw_text, source_metadata = await _process_image_input(file)
    elif input_type == "url":
        raw_text, source_metadata = await _process_url_input(url)
    else:
        raise InputValidationError(
            "Unsupported input_type. Choose 'text', 'image', or 'url'.",
            status_code=422,
        )

    mask_result = mask_sensitive_data(raw_text)
    analysis, analysis_source, fallback_reason = await analyze_with_gemini(
        masked_text=mask_result.masked_text,
        input_type=input_type,
    )

    return AnalyzeResponse(
        status="completed" if analysis_source == "gemini" else "fallback",
        analysis_source=analysis_source,
        fallback_reason=fallback_reason,
        input_type=input_type,
        processed_text=mask_result.masked_text,
        character_count=len(mask_result.masked_text),
        privacy_masked=bool(mask_result.masked_categories),
        masked_fields=mask_result.masked_categories,
        source_metadata=source_metadata,
        scam_category=analysis.scam_category,
        risk_level=analysis.risk_level,
        indicators=analysis.indicators,
        explanation=analysis.explanation,
        recommended_actions=analysis.recommended_actions,
    )
