"""Batch orchestration for generating and rendering all 6 formats/languages with bounded caching."""

import asyncio
import hashlib
import logging
import os
import shutil
import uuid
from pathlib import Path
from typing import Literal

from models.analyze import ScamAnalysisResult
from models.batch import BatchGenerateStatusResponse, BatchItemStatus
from models.generate import GenerateRequest
from models.render import (
    RenderCarouselResponse,
    RenderPosterResponse,
    RenderReelResponse,
)
from services.generate_service import generate_awareness_content
from services.renderers import (
    render_carousel_assets,
    render_poster_assets,
    render_reel_assets,
)

logger = logging.getLogger(__name__)

GENERATED_ROOT = Path(
    os.getenv("GENERATED_DIR") or (Path(__file__).resolve().parent.parent / "generated")
)
MAX_CACHED_BATCHES = 30

COMBINATIONS: list[tuple[Literal["carousel", "poster", "reel"], Literal["en", "hi"]]] = [
    ("carousel", "en"),
    ("carousel", "hi"),
    ("poster", "en"),
    ("poster", "hi"),
    ("reel", "en"),
    ("reel", "hi"),
]

GEMINI_SEMAPHORE = asyncio.Semaphore(6)
RENDER_SEMAPHORE = asyncio.Semaphore(2)

_BATCHES_BY_ID: dict[str, BatchGenerateStatusResponse] = {}
_CACHE_KEY_TO_BATCH_ID: dict[str, str] = {}
_ACTIVE_TASKS: dict[str, asyncio.Task[None]] = {}


def make_item_key(fmt: str, lang: str) -> str:
    return f"{fmt}_{lang}"


def compute_analysis_cache_key(analysis: ScamAnalysisResult) -> str:
    payload = analysis.model_dump_json()
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def _file_url(base_url: str, job_id: str, filename: str) -> str:
    return f"{base_url.rstrip('/')}/api/render/files/{job_id}/{filename}"


def _cached_files_exist(batch: BatchGenerateStatusResponse) -> bool:
    """Verify rendered job folders for a cached batch still exist on disk."""
    for item in batch.items.values():
        if item.status != "completed" or not item.rendered:
            continue
        job_id = item.rendered.get("job_id")
        if not job_id or not (GENERATED_ROOT / job_id).is_dir():
            return False
    return True


def _evict_oldest_batches_if_needed() -> None:
    """Keep cached batches and their generated asset directories bounded."""
    if len(_BATCHES_BY_ID) < MAX_CACHED_BATCHES:
        return

    for old_id in list(_BATCHES_BY_ID.keys()):
        if len(_BATCHES_BY_ID) < MAX_CACHED_BATCHES:
            break
        old_batch = _BATCHES_BY_ID.get(old_id)
        if old_batch is None or old_batch.status == "running":
            continue
        _BATCHES_BY_ID.pop(old_id, None)
        if _CACHE_KEY_TO_BATCH_ID.get(old_batch.cache_key) == old_id:
            _CACHE_KEY_TO_BATCH_ID.pop(old_batch.cache_key, None)
        for item in old_batch.items.values():
            job_id = (item.rendered or {}).get("job_id")
            if job_id:
                shutil.rmtree(GENERATED_ROOT / job_id, ignore_errors=True)


def _recompute_batch_summary(batch: BatchGenerateStatusResponse) -> None:
    completed = sum(1 for item in batch.items.values() if item.status == "completed")
    failed = sum(1 for item in batch.items.values() if item.status == "failed")
    pending_or_active = sum(
        1
        for item in batch.items.values()
        if item.status in ("pending", "generating", "rendering")
    )
    batch.completed_count = completed
    batch.failed_count = failed
    if pending_or_active > 0:
        batch.status = "running"
    elif failed == 0:
        batch.status = "completed"
    elif completed == 0:
        batch.status = "failed"
    else:
        batch.status = "partial"


async def _process_single_item(
    batch: BatchGenerateStatusResponse,
    analysis: ScamAnalysisResult,
    fmt: Literal["carousel", "poster", "reel"],
    lang: Literal["en", "hi"],
    base_url: str,
) -> None:
    key = make_item_key(fmt, lang)
    item = batch.items[key]
    try:
        item.status = "generating"
        async with GEMINI_SEMAPHORE:
            gen_resp = await generate_awareness_content(
                GenerateRequest(analysis=analysis, language=lang, format=fmt)
            )
        item.generated = gen_resp.model_dump()

        item.status = "rendering"
        job_id = str(uuid.uuid4())
        job_dir = GENERATED_ROOT / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        async with RENDER_SEMAPHORE:
            if fmt == "carousel":
                slide_paths, zip_path = await render_carousel_assets(
                    content=gen_resp.content,  # type: ignore[arg-type]
                    language=lang,
                    output_dir=job_dir,
                )
                rendered = RenderCarouselResponse(
                    job_id=job_id,
                    slide_urls=[_file_url(base_url, job_id, p.name) for p in slide_paths],
                    zip_url=_file_url(base_url, job_id, zip_path.name),
                ).model_dump()
            elif fmt == "poster":
                png_path, pdf_path = await render_poster_assets(
                    content=gen_resp.content,  # type: ignore[arg-type]
                    language=lang,
                    output_dir=job_dir,
                )
                rendered = RenderPosterResponse(
                    job_id=job_id,
                    png_url=_file_url(base_url, job_id, png_path.name),
                    pdf_url=_file_url(base_url, job_id, pdf_path.name),
                ).model_dump()
            else:
                mp4_path, duration_s, tts_engine = await render_reel_assets(
                    content=gen_resp.content,  # type: ignore[arg-type]
                    language=lang,
                    output_dir=job_dir,
                )
                rendered = RenderReelResponse(
                    job_id=job_id,
                    video_url=_file_url(base_url, job_id, mp4_path.name),
                    duration_seconds=duration_s,
                    tts_engine=tts_engine,
                ).model_dump()

        item.rendered = rendered
        item.status = "completed"
    except Exception as exc:
        logger.exception("Batch item %s failed", key)
        item.error = str(exc) or "Unexpected rendering error."
        item.status = "failed"
    finally:
        _recompute_batch_summary(batch)


async def _run_batch(
    batch: BatchGenerateStatusResponse,
    analysis: ScamAnalysisResult,
    base_url: str,
) -> None:
    tasks = [
        _process_single_item(batch, analysis, fmt, lang, base_url)
        for fmt, lang in COMBINATIONS
    ]
    await asyncio.gather(*tasks)
    _recompute_batch_summary(batch)


def start_batch_generation(
    analysis: ScamAnalysisResult,
    base_url: str,
    force_regenerate: bool = False,
) -> BatchGenerateStatusResponse:
    """Start (or return cached/active) batch generation for all 6 format/language pairs."""
    cache_key = compute_analysis_cache_key(analysis)

    if not force_regenerate and cache_key in _CACHE_KEY_TO_BATCH_ID:
        existing_id = _CACHE_KEY_TO_BATCH_ID[cache_key]
        existing = _BATCHES_BY_ID.get(existing_id)
        if existing is not None:
            if existing.status == "running":
                return existing
            if existing.status == "completed" and _cached_files_exist(existing):
                existing.cached = True
                return existing

    _evict_oldest_batches_if_needed()

    batch_id = str(uuid.uuid4())
    items = {
        make_item_key(fmt, lang): BatchItemStatus(
            key=make_item_key(fmt, lang),
            format=fmt,
            language=lang,
            status="pending",
        )
        for fmt, lang in COMBINATIONS
    }
    batch = BatchGenerateStatusResponse(
        batch_id=batch_id,
        cache_key=cache_key,
        status="running",
        cached=False,
        completed_count=0,
        failed_count=0,
        total_count=len(COMBINATIONS),
        items=items,
    )
    _BATCHES_BY_ID[batch_id] = batch
    _CACHE_KEY_TO_BATCH_ID[cache_key] = batch_id

    task = asyncio.create_task(_run_batch(batch, analysis, base_url))
    _ACTIVE_TASKS[batch_id] = task
    task.add_done_callback(lambda _: _ACTIVE_TASKS.pop(batch_id, None))
    return batch


def get_batch_status(batch_id: str) -> BatchGenerateStatusResponse | None:
    """Retrieve current status and generated/rendered outputs for a batch job."""
    return _BATCHES_BY_ID.get(batch_id)
