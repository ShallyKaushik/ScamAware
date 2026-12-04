"""API routes for one-click batch generation and polling across all 6 assets."""

from fastapi import APIRouter, HTTPException, Request

from models.batch import BatchGenerateRequest, BatchGenerateStatusResponse
from routes.render import resolve_base_url
from services.batch_service import get_batch_status, start_batch_generation

router = APIRouter(prefix="/api/batch", tags=["Batch Generation"])


@router.post("/generate", response_model=BatchGenerateStatusResponse)
async def start_batch(
    payload: BatchGenerateRequest,
    request: Request,
) -> BatchGenerateStatusResponse:
    """Start (or reuse cached) generation and rendering for all 6 format/language pairs."""
    return start_batch_generation(
        analysis=payload.analysis,
        base_url=resolve_base_url(request),
        force_regenerate=payload.force_regenerate,
    )


@router.get("/{batch_id}", response_model=BatchGenerateStatusResponse)
async def fetch_batch_status(batch_id: str) -> BatchGenerateStatusResponse:
    """Return live progress and completed outputs for a batch generation job."""
    batch = get_batch_status(batch_id)
    if batch is None:
        raise HTTPException(
            status_code=404,
            detail="Batch job was not found or expired after a server restart. Please run Analyze or Regenerate again.",
        )
    return batch
