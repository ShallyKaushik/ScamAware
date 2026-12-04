"""Pydantic request and response schemas for visual media rendering."""

from typing import Literal

from pydantic import BaseModel

from models.generate import CarouselContent, PosterContent, ReelContent


class RenderCarouselRequest(BaseModel):
    """Request payload to render carousel slides as PNGs and ZIP."""

    language: Literal["en", "hi"] = "en"
    content: CarouselContent


class RenderCarouselResponse(BaseModel):
    """Rendered carousel PNG slide URLs and ZIP archive URL."""

    job_id: str
    format: Literal["carousel"] = "carousel"
    slide_urls: list[str]
    zip_url: str


class RenderPosterRequest(BaseModel):
    """Request payload to render static awareness poster PNG and A4 PDF."""

    language: Literal["en", "hi"] = "en"
    content: PosterContent


class RenderPosterResponse(BaseModel):
    """Rendered poster PNG and A4 PDF URLs."""

    job_id: str
    format: Literal["poster"] = "poster"
    png_url: str
    pdf_url: str


class RenderReelRequest(BaseModel):
    """Request payload to render a vertical 9:16 MP4 awareness reel."""

    language: Literal["en", "hi"] = "en"
    content: ReelContent


class RenderReelResponse(BaseModel):
    """Rendered reel MP4 URL and metadata."""

    job_id: str
    format: Literal["reel"] = "reel"
    video_url: str
    duration_seconds: float
    tts_engine: str
