from fastapi import APIRouter

from models.analyze import AnalyzeRequest, AnalyzeResponse
from services.analyze_service import analyze_input

router = APIRouter(prefix="/api", tags=["Analysis"])


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_scam_input(payload: AnalyzeRequest) -> AnalyzeResponse:
    """Validate and process input for scam analysis (placeholder)."""
    return analyze_input(payload)
