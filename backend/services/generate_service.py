"""Service orchestrating multilingual awareness content generation."""

from typing import Callable, Coroutine, Literal

from models.analyze import ScamAnalysisResult
from models.generate import GeneratedContent, GenerateRequest, GenerateResponse
from services.formats import generate_carousel, generate_poster, generate_reel

FormatGenerator = Callable[
    [ScamAnalysisResult, Literal["en", "hi"]],
    Coroutine[
        None,
        None,
        tuple[GeneratedContent, Literal["gemini", "rule_based_fallback"], str | None],
    ],
]

FORMAT_GENERATORS: dict[Literal["carousel", "poster", "reel"], FormatGenerator] = {
    "carousel": generate_carousel,
    "poster": generate_poster,
    "reel": generate_reel,
}


async def generate_awareness_content(payload: GenerateRequest) -> GenerateResponse:
    """Generate awareness content in the requested language and format."""
    generator = FORMAT_GENERATORS[payload.format]
    content, source, fallback_reason = await generator(
        payload.analysis,
        payload.language,
    )

    return GenerateResponse(
        status="completed" if source == "gemini" else "fallback",
        generation_source=source,
        fallback_reason=fallback_reason,
        language=payload.language,
        format=payload.format,
        content=content,
    )
