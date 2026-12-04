"""Upgraded Carousel renderer: distinct hook, storytelling slides, and action finale."""

import asyncio
import html
import math
import zipfile
from pathlib import Path
from typing import Literal

from PIL import Image

from models.generate import CarouselContent
from services.renderers.browser_renderer import render_html_to_png
from services.renderers.visual_assets import (
    classify_scam_theme,
    get_category_svg,
    get_story_svg,
)

SLIDE_WIDTH = 1080
SLIDE_HEIGHT = 1080

STORY_ROLES: list[Literal["trap", "redflag", "shield", "verify"]] = [
    "trap",
    "redflag",
    "shield",
    "verify",
]


def _build_slide_card_html(
    slide_number: int,
    total_slides: int,
    slide_text: str,
    scam_category: str,
    official_guidance: str,
    branding: str,
    language: Literal["en", "hi"],
) -> str:
    """Build an isolated 1080x1080 slide card fragment for batched grid rendering."""
    is_first = slide_number == 1
    is_last = slide_number == total_slides
    theme = classify_scam_theme(scam_category, slide_text)

    dots_html = "".join(
        f'<span class="dot {"active" if i == slide_number else ""}"></span>'
        for i in range(1, total_slides + 1)
    )

    if is_first:
        svg_graphic = get_category_svg(theme, size=230)
        kicker = "साइबर सुरक्षा चेतावनी" if language == "hi" else "SCAM ALERT"
        swipe_hint = (
            "सुरक्षा कदम जानने के लिए आगे स्वाइप करें →"
            if language == "hi"
            else "SWIPE TO LEARN HOW TO STAY SAFE →"
        )
        bg = "linear-gradient(145deg, #0f172a 0%, #0f2942 65%, #1e3a5f 100%)"
        text_color = "#f8fafc"
        muted_color = "#cbd5e1"
        border_color = "rgba(255,255,255,0.16)"
        dot_color = "rgba(255,255,255,0.28)"
        kicker_bg = "#991b1b"
        extra_block = f'<div class="swipe-pill">{html.escape(swipe_hint)}</div>'
        center_class = "hook-layout"
    elif is_last:
        svg_graphic = get_story_svg("report", size=190)
        kicker = "आगे क्या करें" if language == "hi" else "WHAT TO DO NEXT"
        bg = "#0f2942"
        text_color = "#ffffff"
        muted_color = "#cbd5e1"
        border_color = "rgba(255,255,255,0.18)"
        dot_color = "rgba(255,255,255,0.28)"
        kicker_bg = "#1e3a5f"
        extra_block = f'<div class="guidance-box">{html.escape(official_guidance)}</div>'
        center_class = "action-layout"
    else:
        role = STORY_ROLES[(slide_number - 2) % len(STORY_ROLES)]
        svg_graphic = get_story_svg(role, size=170)
        role_titles_en = {
            "trap": "HOW THE TRAP WORKS",
            "redflag": "KEY WARNING SIGN",
            "shield": "PROTECT YOURSELF",
            "verify": "VERIFY FIRST",
        }
        role_titles_hi = {
            "trap": "स्कैम का तरीका",
            "redflag": "मुख्य चेतावनी संकेत",
            "shield": "सुरक्षा नियम",
            "verify": "पहले पुष्टि करें",
        }
        kicker = role_titles_hi[role] if language == "hi" else role_titles_en[role]
        if slide_number % 2 == 0:
            bg = "#f8fafc"
            text_color = "#0f172a"
            muted_color = "#475569"
            border_color = "#cbd5e1"
            dot_color = "#cbd5e1"
            kicker_bg = "#1d4ed8"
        else:
            bg = "#0f172a"
            text_color = "#f8fafc"
            muted_color = "#cbd5e1"
            border_color = "rgba(255,255,255,0.16)"
            dot_color = "rgba(255,255,255,0.28)"
            kicker_bg = "#1e3a5f"
        extra_block = ""
        center_class = "story-layout"

    slide_badge = (
        f"स्लाइड {slide_number}/{total_slides}"
        if language == "hi"
        else f"{slide_number} / {total_slides}"
    )
    headline_sz = 62 if is_first else 58
    style_vars = (
        f"--card-bg: {bg}; --text-color: {text_color}; --muted-color: {muted_color}; "
        f"--border-color: {border_color}; --dot-color: {dot_color}; "
        f"--kicker-bg: {kicker_bg}; --headline-sz: {headline_sz}px;"
    )

    return f"""
  <article class="slide-card" style="{style_vars}">
    <div class="top-bar">
      <span class="kicker">{html.escape(kicker)}</span>
      <span class="counter">{html.escape(slide_badge)}</span>
    </div>
    <div class="{center_class}">
      <div class="visual-row">{svg_graphic}</div>
      <h1 class="headline">{html.escape(slide_text)}</h1>
      {extra_block}
    </div>
    <div class="footer">
      <div class="dots">{dots_html}</div>
      <div class="brand">{html.escape(branding)}</div>
    </div>
  </article>"""


def _build_carousel_sheet_html(
    content: CarouselContent,
    language: Literal["en", "hi"],
    cols: int,
    rows: int,
) -> str:
    """Build a single HTML sheet containing all 1080x1080 carousel slides in a grid."""
    total = len(content.slides)
    cards_html = "".join(
        _build_slide_card_html(
            slide_number=slide.slide_number,
            total_slides=total,
            slide_text=slide.text,
            scam_category=content.scam_category,
            official_guidance=content.official_guidance,
            branding=content.branding,
            language=language,
        )
        for slide in content.slides
    )
    sheet_w = cols * SLIDE_WIDTH
    sheet_h = rows * SLIDE_HEIGHT

    return f"""<!doctype html>
<html lang="{language}">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {sheet_w}px;
    height: {sheet_h}px;
    overflow: hidden;
    background: #0f172a;
    display: grid;
    grid-template-columns: repeat({cols}, {SLIDE_WIDTH}px);
    grid-template-rows: repeat({rows}, {SLIDE_HEIGHT}px);
    font-family: "Noto Sans Devanagari", "Noto Sans", "Lohit Devanagari", "Nirmala UI", "Segoe UI", "DejaVu Sans", system-ui, sans-serif;
  }}
  .slide-card {{
    width: {SLIDE_WIDTH}px;
    height: {SLIDE_HEIGHT}px;
    overflow: hidden;
    background: var(--card-bg);
    color: var(--text-color);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 68px;
  }}
  .top-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 2px solid var(--border-color);
    padding-bottom: 24px;
  }}
  .kicker {{
    display: inline-block;
    padding: 10px 20px;
    border-radius: 8px;
    background: var(--kicker-bg);
    color: #ffffff;
    font-size: 20px;
    font-weight: 800;
    letter-spacing: 0.08em;
  }}
  .counter {{
    font-size: 22px;
    font-weight: 700;
    color: var(--muted-color);
  }}
  .hook-layout, .story-layout, .action-layout {{
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 36px;
    flex: 1;
    padding: 28px 0;
  }}
  .visual-row {{
    display: flex;
    align-items: center;
    gap: 36px;
  }}
  .headline {{
    font-size: var(--headline-sz);
    line-height: 1.24;
    font-weight: 800;
    letter-spacing: -0.01em;
  }}
  .swipe-pill {{
    display: inline-block;
    align-self: flex-start;
    padding: 14px 24px;
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.28);
    font-size: 22px;
    font-weight: 700;
    color: #93c5fd;
    letter-spacing: 0.04em;
  }}
  .guidance-box {{
    padding: 24px 28px;
    border-radius: 12px;
    background: #ffffff;
    color: #0f172a;
    border-left: 10px solid #10b981;
    font-size: 25px;
    line-height: 1.45;
    font-weight: 600;
  }}
  .footer {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-top: 2px solid var(--border-color);
    padding-top: 24px;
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
    background: var(--dot-color);
  }}
  .dot.active {{
    width: 34px;
    background: #2563eb;
  }}
  .brand {{
    font-size: 22px;
    font-weight: 800;
    color: var(--text-color);
    letter-spacing: 0.02em;
  }}
</style>
</head>
<body>{cards_html}</body>
</html>"""


def _split_and_zip_carousel(
    sheet_path: Path,
    slide_numbers: list[int],
    cols: int,
    output_dir: Path,
) -> tuple[list[Path], Path]:
    """Slice rendered grid sheet into individual 1080x1080 slide PNGs and bundle ZIP."""
    slide_paths: list[Path] = []
    with Image.open(sheet_path) as sheet_img:
        rgb_sheet = sheet_img.convert("RGB")
        for idx, slide_num in enumerate(slide_numbers):
            col = idx % cols
            row = idx // cols
            box = (
                col * SLIDE_WIDTH,
                row * SLIDE_HEIGHT,
                (col + 1) * SLIDE_WIDTH,
                (row + 1) * SLIDE_HEIGHT,
            )
            slide_path = output_dir / f"slide_{slide_num}.png"
            rgb_sheet.crop(box).save(slide_path, format="PNG")
            slide_paths.append(slide_path)

    zip_path = output_dir / "carousel_slides.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in slide_paths:
            zf.write(path, arcname=path.name)

    return slide_paths, zip_path


async def render_carousel_assets(
    content: CarouselContent,
    language: Literal["en", "hi"],
    output_dir: Path,
) -> tuple[list[Path], Path]:
    """Render all carousel slides in a single browser pass and bundle into a ZIP file."""
    output_dir.mkdir(parents=True, exist_ok=True)
    total = len(content.slides)
    cols = min(total, 4)
    rows = math.ceil(total / cols)
    sheet_path = output_dir / "_slides_sheet.png"

    try:
        sheet_html = _build_carousel_sheet_html(content, language, cols=cols, rows=rows)
        await render_html_to_png(
            html_content=sheet_html,
            output_png=sheet_path,
            width=cols * SLIDE_WIDTH,
            height=rows * SLIDE_HEIGHT,
        )
        return await asyncio.to_thread(
            _split_and_zip_carousel,
            sheet_path,
            [s.slide_number for s in content.slides],
            cols,
            output_dir,
        )
    finally:
        sheet_path.unlink(missing_ok=True)
