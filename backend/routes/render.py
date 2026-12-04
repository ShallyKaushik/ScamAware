"""API routes for rendering visual assets (Carousel PNG/ZIP, Poster PNG/PDF, Reel MP4)."""

import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import FileResponse

from models.render import (
    RenderCarouselRequest,
    RenderCarouselResponse,
    RenderPosterRequest,
    RenderPosterResponse,
    RenderReelRequest,
    RenderReelResponse,
)
from services.renderers import (
    render_carousel_assets,
    render_poster_assets,
    render_reel_assets,
)

GENERATED_ROOT = Path(__file__).resolve().parent.parent / "generated"

MEDIA_TYPES = {
    ".png": "image/png",
    ".zip": "application/zip",
    ".pdf": "application/pdf",
    ".mp4": "video/mp4",
}

router = APIRouter(prefix="/api/render", tags=["Visual Rendering"])


def _create_job_dir() -> tuple[str, Path]:
    job_id = str(uuid.uuid4())
    job_dir = GENERATED_ROOT / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    return job_id, job_dir


def _build_file_url(request: Request, job_id: str, filename: str) -> str:
    base = str(request.base_url).rstrip("/")
    return f"{base}/api/render/files/{job_id}/{filename}"


@router.post("/carousel", response_model=RenderCarouselResponse)
async def render_carousel(
    payload: RenderCarouselRequest,
    request: Request,
) -> RenderCarouselResponse:
    """Render carousel slides to PNG images and a downloadable ZIP archive."""
    job_id, job_dir = _create_job_dir()
    slide_paths, zip_path = await render_carousel_assets(
        content=payload.content,
        language=payload.language,
        output_dir=job_dir,
    )
    return RenderCarouselResponse(
        job_id=job_id,
        slide_urls=[_build_file_url(request, job_id, p.name) for p in slide_paths],
        zip_url=_build_file_url(request, job_id, zip_path.name),
    )


@router.post("/poster", response_model=RenderPosterResponse)
async def render_poster(
    payload: RenderPosterRequest,
    request: Request,
) -> RenderPosterResponse:
    """Render static awareness poster to PNG and A4 PDF."""
    job_id, job_dir = _create_job_dir()
    png_path, pdf_path = await render_poster_assets(
        content=payload.content,
        language=payload.language,
        output_dir=job_dir,
    )
    return RenderPosterResponse(
        job_id=job_id,
        png_url=_build_file_url(request, job_id, png_path.name),
        pdf_url=_build_file_url(request, job_id, pdf_path.name),
    )


@router.post("/reel", response_model=RenderReelResponse)
async def render_reel(
    payload: RenderReelRequest,
    request: Request,
) -> RenderReelResponse:
    """Render reel script to a 9:16 vertical MP4 with local TTS and captions."""
    job_id, job_dir = _create_job_dir()
    mp4_path, duration_seconds, tts_engine = await render_reel_assets(
        content=payload.content,
        language=payload.language,
        output_dir=job_dir,
    )
    return RenderReelResponse(
        job_id=job_id,
        video_url=_build_file_url(request, job_id, mp4_path.name),
        duration_seconds=duration_seconds,
        tts_engine=tts_engine,
    )


@router.get("/files/{job_id}/{filename}")
async def serve_generated_file(
    job_id: str,
    filename: str,
    download: bool = Query(default=False),
) -> FileResponse:
    """Serve or download generated PNG, ZIP, PDF, or MP4 files safely."""
    try:
        uuid.UUID(job_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid job ID.") from exc

    if (
        not filename
        or "/" in filename
        or "\\" in filename
        or ".." in filename
        or Path(filename).name != filename
    ):
        raise HTTPException(status_code=400, detail="Invalid filename.")

    ext = Path(filename).suffix.lower()
    if ext not in MEDIA_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported file type.")

    job_dir = (GENERATED_ROOT / job_id).resolve()
    file_path = (job_dir / filename).resolve()
    if file_path.parent != job_dir or not file_path.is_file():
        raise HTTPException(status_code=404, detail="Generated file not found.")

    headers = {}
    if download:
        headers["Content-Disposition"] = f'attachment; filename="{filename}"'

    return FileResponse(
        path=file_path,
        media_type=MEDIA_TYPES[ext],
        headers=headers,
    )
