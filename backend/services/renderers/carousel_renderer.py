"""Carousel renderer: converts CarouselContent JSON to PNG slides and a ZIP archive."""

import html
import zipfile
from pathlib import Path
from typing import Literal

from models.generate import CarouselContent
from services.renderers.browser_renderer import render_html_to_png

SLIDE_WIDTH = 1080
SLIDE_HEIGHT = 1080


def _build_slide_html(
    slide_number: int,
    total_slides: int,
    slide_text: str,
    official_guidance: str,
    branding: str,
    language: Literal["en", "hi"],
) -> str:
    """Build self-contained HTML for a single 1080x1080 Instagram carousel slide."""
    is_first = slide_number == 1
    is_last = slide_number == total_slides

    badge_label = (
        f"स्लाइड {slide_number} / {total_slides}"
        if language == "hi"
        else f"SLIDE {slide_number} OF {total_slides}"
    )
    alert_pill = (
        "स्कैम चेतावनी" if language == "hi" else "SCAM ALERT"
    )
    if is_last:
        alert_pill = "सुरक्षा एवं शिकायत" if language == "hi" else "STAY SAFE & REPORT"

    dots_html = "".join(
        f'<span class="dot {"active" if i == slide_number else ""}"></span>'
        for i in range(1, total_slides + 1)
    )

    accent_gradient = (
        "linear-gradient(135deg, #0f172a 0%, #312e81 55%, #1e1b4b 100%)"
        if not is_first
        else "linear-gradient(135deg, #1e1b4b 0%, #7f1d1d 55%, #0f172a 100%)"
    )

    guidance_block = ""
    if is_last:
        guidance_block = (
            f'<div class="guidance">{html.escape(official_guidance)}</div>'
        )

    return f"""<!doctype html>
<html lang="{language}">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {SLIDE_WIDTH}px;
    height: {SLIDE_HEIGHT}px;
    overflow: hidden;
    background: {accent_gradient};
    color: #f8fafc;
    font-family: "Nirmala UI", "Segoe UI", system-ui, sans-serif;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 72px;
    position: relative;
  }}
  .glow {{
    position: absolute;
    width: 520px;
    height: 520px;
    border-radius: 999px;
    background: radial-gradient(circle, rgba(99, 102, 241, 0.28) 0%, rgba(15, 23, 42, 0) 70%);
    top: -120px;
    right: -120px;
    pointer-events: none;
  }}
  .top-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    z-index: 1;
  }}
  .pill {{
    display: inline-block;
    padding: 12px 24px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.25);
    font-size: 22px;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: #e0e7ff;
  }}
  .slide-count {{
    font-size: 22px;
    font-weight: 600;
    color: #cbd5e1;
  }}
  .center {{
    z-index: 1;
    display: flex;
    flex-direction: column;
    gap: 32px;
  }}
  .main-text {{
    font-size: 64px;
    line-height: 1.28;
    font-weight: 700;
    color: #ffffff;
    text-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
    word-break: break-word;
  }}
  .guidance {{
    padding: 22px 26px;
    border-radius: 18px;
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(52, 211, 153, 0.45);
    font-size: 24px;
    line-height: 1.45;
    color: #d1fae5;
    font-weight: 500;
  }}
  .footer {{
    z-index: 1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-top: 1px solid rgba(255, 255, 255, 0.16);
    padding-top: 28px;
  }}
  .dots {{
    display: flex;
    gap: 10px;
    align-items: center;
  }}
  .dot {{
    width: 12px;
    height: 12px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.28);
  }}
  .dot.active {{
    width: 34px;
    background: #818cf8;
  }}
  .brand {{
    font-size: 24px;
    font-weight: 700;
    color: #e0e7ff;
    letter-spacing: 0.02em;
  }}
</style>
</head>
<body>
  <div class="glow"></div>
  <div class="top-bar">
    <span class="pill">{html.escape(alert_pill)}</span>
    <span class="slide-count">{html.escape(badge_label)}</span>
  </div>
  <div class="center">
    <div class="main-text">{html.escape(slide_text)}</div>
    {guidance_block}
  </div>
  <div class="footer">
    <div class="dots">{dots_html}</div>
    <div class="brand">{html.escape(branding)}</div>
  </div>
</body>
</html>"""


async def render_carousel_assets(
    content: CarouselContent,
    language: Literal["en", "hi"],
    output_dir: Path,
) -> tuple[list[Path], Path]:
    """Render all carousel slides to PNG files and bundle them into a ZIP file."""
    output_dir.mkdir(parents=True, exist_ok=True)
    total = len(content.slides)
    slide_paths: list[Path] = []

    for slide in content.slides:
        slide_path = output_dir / f"slide_{slide.slide_number}.png"
        slide_html = _build_slide_html(
            slide_number=slide.slide_number,
            total_slides=total,
            slide_text=slide.text,
            official_guidance=content.official_guidance,
            branding=content.branding,
            language=language,
        )
        await render_html_to_png(
            html_content=slide_html,
            output_png=slide_path,
            width=SLIDE_WIDTH,
            height=SLIDE_HEIGHT,
        )
        slide_paths.append(slide_path)

    zip_path = output_dir / "carousel_slides.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in slide_paths:
            zf.write(path, arcname=path.name)

    return slide_paths, zip_path
