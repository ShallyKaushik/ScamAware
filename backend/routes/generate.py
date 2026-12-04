from fastapi import APIRouter

from models.generate import GenerateRequest, GenerateResponse
from services.generate_service import generate_awareness_content

router = APIRouter(prefix="/api", tags=["Awareness Content"])


@router.post("/generate", response_model=GenerateResponse)
async def generate_content(payload: GenerateRequest) -> GenerateResponse:
    """Generate English or Hindi awareness content from a scam analysis result."""
    return await generate_awareness_content(payload)
