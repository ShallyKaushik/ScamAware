from models.analyze import AnalyzeRequest, AnalyzeResponse


def analyze_input(payload: AnalyzeRequest) -> AnalyzeResponse:
    """Placeholder business logic for processing and analyzing scam input."""
    return AnalyzeResponse(
        status="placeholder",
        input_type=payload.input_type,
        character_count=len(payload.content),
        risk_level="pending",
        summary=(
            "Input validated successfully. Scam analysis logic is not implemented yet."
        ),
        indicators=[],
    )
