"""Gemini API scam analysis service with structured output and safe fallback."""

import asyncio
import json
import logging
import os
from typing import Literal

import httpx
import httpx2
from google import genai
from google.genai import errors, types
from pydantic import ValidationError

from models.analyze import ScamAnalysisResult
from services.fallback_service import run_rule_based_fallback

logger = logging.getLogger(__name__)

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
GEMINI_TIMEOUT_MS = 15000
MAX_PROMPT_CHARS = 8000

SYSTEM_INSTRUCTION = (
    "You are a scam-awareness assistant for ScamAware. "
    "Analyze the provided privacy-masked text (note: tags like [PHONE], [EMAIL], "
    "[UPI_ID], and [ACCOUNT_NUMBER] are intentional privacy placeholders). "
    "Identify the scam_category, risk_level ('Low', 'Medium', or 'High'), "
    "suspicious indicators, a clear plain-language explanation, and practical "
    "recommended_actions. "
    "Important safety rules: Do NOT invent or output specific phone numbers, "
    "helpline numbers, URLs, email addresses, or claim official government or "
    "legal advice. Provide only general, safe digital-hygiene guidance."
)


def _is_placeholder_or_missing(api_key: str | None) -> bool:
    """Check whether the Gemini API key is unset or still a placeholder."""
    if not api_key:
        return True
    cleaned = api_key.strip()
    return not cleaned or cleaned == "your_gemini_api_key_here"


def _classify_api_error(exc: errors.APIError) -> str:
    """Convert a Gemini APIError into a safe, non-secret reason message."""
    code = getattr(exc, "code", None)
    message = (getattr(exc, "message", "") or "").lower()

    if code in (401, 403) or (
        code == 400 and ("api key" in message or "api_key" in message)
    ):
        return "Gemini API key is invalid or unauthorized."
    if code == 429:
        return "Gemini API rate limit exceeded."
    if code in (408, 504):
        return "Gemini API request timed out."
    if code == 404:
        return "Configured Gemini model was not found or is unavailable."
    if code in (500, 502, 503):
        return "Gemini API service is currently unavailable."
    return f"Gemini API returned an error (status {code or 'unknown'})."


async def analyze_with_gemini(
    masked_text: str,
    input_type: Literal["text", "image", "url"],
) -> tuple[ScamAnalysisResult, Literal["gemini", "rule_based_fallback"], str | None]:
    """Analyze privacy-masked text using Gemini, falling back to rules on failure."""
    api_key = os.getenv("GEMINI_API_KEY")
    model_name = (os.getenv("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL).strip()

    if _is_placeholder_or_missing(api_key):
        reason = "Gemini API key is not configured."
        logger.warning("%s Using rule-based fallback.", reason)
        return run_rule_based_fallback(masked_text, input_type, reason), "rule_based_fallback", reason

    prompt = (
        f"Input source type: {input_type}\n"
        f"Privacy-masked content:\n"
        f"\"\"\"\n{masked_text[:MAX_PROMPT_CHARS]}\n\"\"\""
    )

    try:
        client = genai.Client(
            api_key=api_key.strip(),
            http_options=types.HttpOptions(timeout=GEMINI_TIMEOUT_MS),
        )
        response = await client.aio.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.2,
                response_mime_type="application/json",
                response_schema=ScamAnalysisResult,
            ),
        )

        parsed = getattr(response, "parsed", None)
        if isinstance(parsed, ScamAnalysisResult):
            return parsed, "gemini", None

        raw_text = (getattr(response, "text", None) or "").strip()
        if not raw_text:
            raise ValueError("Empty response from Gemini.")

        result = ScamAnalysisResult.model_validate_json(raw_text)
        return result, "gemini", None

    except errors.APIError as exc:
        reason = _classify_api_error(exc)
        logger.warning("Gemini APIError (%s). Using rule-based fallback.", reason)
    except (TimeoutError, asyncio.TimeoutError, httpx.TimeoutException, httpx2.TimeoutException):
        reason = "Gemini API request timed out."
        logger.warning("%s Using rule-based fallback.", reason)
    except (httpx.HTTPError, httpx2.HTTPError, ConnectionError, OSError):
        reason = "Gemini API service is unreachable."
        logger.warning("%s Using rule-based fallback.", reason)
    except (ValidationError, ValueError, json.JSONDecodeError):
        reason = "Gemini API returned an invalid response format."
        logger.warning("%s Using rule-based fallback.", reason)
    except Exception:
        reason = "Gemini API encountered an unexpected error."
        logger.exception("Unexpected error during Gemini call. Using rule-based fallback.")

    return run_rule_based_fallback(masked_text, input_type, reason), "rule_based_fallback", reason
