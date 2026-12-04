from models.generate import GenerateRequest, GenerateResponse


def generate_awareness_content(payload: GenerateRequest) -> GenerateResponse:
    """Placeholder business logic for generating scam awareness content."""
    return GenerateResponse(
        status="placeholder",
        topic=payload.topic,
        format=payload.format,
        target_audience=payload.target_audience,
        content=(
            f"Placeholder {payload.format} about '{payload.topic}' "
            f"for {payload.target_audience} audience. "
            "Content generation is not implemented yet."
        ),
    )
