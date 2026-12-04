from typing import Literal

from fastapi import APIRouter, File, Form, UploadFile

from models.analyze import AnalyzeResponse
from services.analyze_service import analyze_input

router = APIRouter(prefix="/api", tags=["Analysis"])


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_scam_input(
    input_type: Literal["text", "image", "url"] = Form(
        ...,
        description="Type of input to process: 'text', 'image', or 'url'.",
    ),
    text: str | None = Form(
        default=None,
        description="Suspicious SMS, WhatsApp message, or job offer text (required when input_type='text').",
    ),
    url: str | None = Form(
        default=None,
        description="Public news article or scam advisory URL (required when input_type='url').",
    ),
    file: UploadFile | None = File(
        default=None,
        description="Screenshot image file (required when input_type='image').",
    ),
) -> AnalyzeResponse:
    """Process text, image screenshot, or public article URL with privacy masking."""
    return await analyze_input(
        input_type=input_type,
        text=text,
        url=url,
        file=file,
    )
