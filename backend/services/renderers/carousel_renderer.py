"""Upgraded Carousel renderer: distinct hook, storytelling slides, and action finale."""

import html
import zipfile
from pathlib import Path
from typing import Literal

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


def _build_slide_html(
    slide_number: int,
    total_slides: int,
    slide_text: str,
    scam_category: str,
    official_guidance: str,
    branding: str,
    language: Literal["en", "hi"],
) -> str:
    """Build self-contained HTML for an illustrated 1080x1080 carousel slide."""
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
        extra_block = f'<div class="swipe-pill">{html.escape(swipe_hint)}</div>'
        center_class = "hook-layout"
    elif is_last:
        svg_graphic = get_story_svg("report", size=190)
        kicker = "आगे क्या करें" if language == "hi" else "WHAT TO DO NEXT"
        bg = "#0f2942"
        text_color = "#ffffff"
        muted_color = "#cbd5e1"
        border_color = "rgba(255,255,255,0.18)"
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
        # Alternate light crisp cards with dark navy cards for visual rhythm
        if slide_number % 2 == 0:
            bg = "#f8fafc"
            text_color = "#0f172a"
            muted_color = "#475569"
            border_color = "#cbd5e1"
        else:
            bg = "#0f172a"
            text_color = "#f8fafc"
            muted_color = "#cbd5e1"
            border_color = "rgba(255,255,255,0.16)"
        extra_block = ""
        center_class = "story-layout"

    slide_badge = (
        f"स्लाइड {slide_number}/{total_slides}"
        if language == "hi"
        else f"{slide_number} / {total_slides}"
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
    background: {bg};
    color: {text_color};
    font-family: "Noto Sans Devanagari", "Noto Sans", "Lohit Devanagari", "Nirmala UI", "Segoe UI", "DejaVu Sans", system-ui, sans-serif;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 68px;
  }}
  .top-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 2px solid {border_color};
    padding-bottom: 24px;
  }}
  .kicker {{
    display: inline-block;
    padding: 10px 20px;
    border-radius: 8px;
    background: {"#991b1b" if is_first else ("#1d4ed8" if slide_number % 2 == 0 else "#1e3a5f")};
    color: #ffffff;
    font-size: 20px;
    font-weight: 800;
    letter-spacing: 0.08em;
  }}
  .counter {{
    font-size: 22px;
    font-weight: 700;
    color: {muted_color};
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
    font-size: {62 if is_first else 58}px;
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
    border-top: 2px solid {border_color};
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
    background: {"#cbd5e1" if (not is_first and not is_last and slide_number % 2 == 0) else "rgba(255,255,255,0.28)"};
  }}
  .dot.active {{
    width: 34px;
    background: #2563eb;
  }}
  .brand {{
    font-size: 22px;
    font-weight: 800;
    color: {text_color};
    letter-spacing: 0.02em;
  }}
</style>
</head>
<body>
  <div class="top-bar">
    <span class="kicker">{html.escape(kicker)}</span>
    <span class="counter">{html.escape(slide_badge)}</span>
  </div>

  <div class="{center_class}">
    <div class="visual-row">
      {svg_graphic}
    </div>
    <h1 class="headline">{html.escape(slide_text)}</h1>
    {extra_block}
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
            scam_category=content.scam_category,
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
