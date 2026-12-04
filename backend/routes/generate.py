from fastapi import APIRouter

from models.generate import GenerateRequest, GenerateResponse
from services.generate_service import generate_awareness_content

router = APIRouter(prefix="/api", tags=["Awareness Content"])


@router.post("/generate", response_model=GenerateResponse)
def generate_content(payload: GenerateRequest) -> GenerateResponse:
    """Validate parameters and generate awareness content (placeholder)."""
    return generate_awareness_content(payload)
