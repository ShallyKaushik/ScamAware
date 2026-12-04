"""Upgraded Poster renderer: category-distinct layouts, SVG focal visuals, B&W-friendly contrast."""

import asyncio
import html
from pathlib import Path
from typing import Literal

from models.generate import PosterContent
from services.renderers.browser_renderer import render_html_to_pdf, render_html_to_png
from services.renderers.visual_assets import classify_scam_theme, get_category_svg

POSTER_WIDTH = 1080
POSTER_HEIGHT = 1350

THEME_STYLES = {
    "job": {
        "hero_bg": "#0f2942",
        "accent": "#b45309",
        "accent_soft": "#fffbeb",
        "layout": "split-hero",
    },
    "phishing": {
        "hero_bg": "#111827",
        "accent": "#1d4ed8",
        "accent_soft": "#eff6ff",
        "layout": "bulletin",
    },
    "payment": {
        "hero_bg": "#0f172a",
        "accent": "#047857",
        "accent_soft": "#ecfdf5",
        "layout": "band-grid",
    },
    "general": {
        "hero_bg": "#0f2942",
        "accent": "#991b1b",
        "accent_soft": "#fef2f2",
        "layout": "bulletin",
    },
}


def _build_poster_html(
    content: PosterContent,
    language: Literal["en", "hi"],
    for_pdf: bool = False,
) -> str:
    """Build category-aware, print-ready HTML for PNG or A4 PDF poster."""
    theme_key = classify_scam_theme(content.scam_category, content.headline)
    style = THEME_STYLES[theme_key]
    svg_size = 155 if for_pdf else 195
    focal_svg = get_category_svg(theme_key, size=svg_size)

    kicker = (
        "जन साइबर सुरक्षा सलाह"
        if language == "hi"
        else "PUBLIC CYBER-SAFETY ADVISORY"
    )
    signs_heading = "चेतावनी के संकेत" if language == "hi" else "WARNING SIGNS TO WATCH FOR"
    action_heading = "तुरंत क्या करें" if language == "hi" else "WHAT TO DO RIGHT NOW"
    guidance_heading = (
        "आधिकारिक रिपोर्टिंग सहायता"
        if language == "hi"
        else "OFFICIAL CYBER-SAFETY REPORTING"
    )

    signs_items = "".join(
        f"""
        <li>
          <span class="num">{idx}</span>
          <span class="sign-text">{html.escape(sign)}</span>
        </li>"""
        for idx, sign in enumerate(content.warning_signs, start=1)
    )

    if for_pdf:
        page_rule = "@page { size: A4 portrait; margin: 0; }"
        body_dims = "width: 210mm; min-height: 297mm; padding: 13mm;"
        headline_sz = "25pt"
        sign_sz = "11.8pt"
        action_sz = "12.5pt"
        guidance_sz = "10.5pt"
        pad = "15pt 18pt"
        gap = "12pt"
    else:
        page_rule = ""
        body_dims = f"width: {POSTER_WIDTH}px; height: {POSTER_HEIGHT}px; padding: 44px;"
        headline_sz = "44px"
        sign_sz = "22px"
        action_sz = "24px"
        guidance_sz = "18px"
        pad = "26px 30px"
        gap = "20px"

    layout = style["layout"]

    if layout == "split-hero":
        body_grid_css = "display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 18px;"
    else:
        body_grid_css = "display: flex; flex-direction: column; gap: 18px;"

    hero_direction = "row-reverse" if layout == "band-grid" else "row"

    return f"""<!doctype html>
<html lang="{language}">
<head>
<meta charset="utf-8" />
<style>
  {page_rule}
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  body {{
    {body_dims}
    background: #ffffff;
    color: #0f172a;
    font-family: "Noto Sans Devanagari", "Noto Sans", "Lohit Devanagari", "Nirmala UI", "Segoe UI", "DejaVu Sans", system-ui, sans-serif;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: {gap};
    overflow: hidden;
  }}
  .hero {{
    background: {style["hero_bg"]};
    color: #ffffff;
    border: 3px solid #0f172a;
    border-radius: 14px;
    padding: {pad};
    display: flex;
    flex-direction: {hero_direction};
    align-items: center;
    justify-content: space-between;
    gap: 24px;
  }}
  .hero-copy {{
    flex: 1;
  }}
  .hero-art {{
    flex-shrink: 0;
  }}
  .kicker {{
    display: inline-block;
    padding: 5px 12px;
    border-radius: 4px;
    background: {style["accent"]};
    color: #ffffff;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 0.09em;
    margin-bottom: 12px;
  }}
  .headline {{
    font-size: {headline_sz};
    line-height: 1.18;
    font-weight: 800;
    letter-spacing: -0.015em;
  }}
  .middle-grid {{
    {body_grid_css}
    flex: 1;
  }}
  .card {{
    background: #f8fafc;
    border: 2px solid #334155;
    border-radius: 12px;
    padding: {pad};
  }}
  .section-label {{
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 0.09em;
    color: {style["accent"]};
    margin-bottom: 14px;
    border-bottom: 2px solid #cbd5e1;
    padding-bottom: 8px;
  }}
  ul {{
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }}
  li {{
    display: flex;
    align-items: flex-start;
    gap: 12px;
    font-size: {sign_sz};
    line-height: 1.38;
    color: #0f172a;
    font-weight: 600;
  }}
  .num {{
    flex-shrink: 0;
    width: 30px;
    height: 30px;
    border-radius: 6px;
    background: #0f172a;
    color: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 15px;
  }}
  .action-box {{
    background: {style["accent_soft"]};
    border: 3px solid #0f172a;
    border-left: 12px solid {style["accent"]};
    border-radius: 12px;
    padding: {pad};
    display: flex;
    flex-direction: column;
    justify-content: center;
  }}
  .action-label {{
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 0.09em;
    color: {style["accent"]};
    margin-bottom: 10px;
  }}
  .action-text {{
    font-size: {action_sz};
    line-height: 1.38;
    font-weight: 800;
    color: #0f172a;
  }}
  .footer {{
    background: #0f172a;
    color: #f8fafc;
    border: 2px solid #0f172a;
    border-radius: 12px;
    padding: {pad};
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .guidance-label {{
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 0.09em;
    color: #93c5fd;
  }}
  .guidance-text {{
    font-size: {guidance_sz};
    line-height: 1.42;
    color: #ffffff;
    font-weight: 500;
  }}
  .brand-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1px solid rgba(255, 255, 255, 0.22);
    padding-top: 10px;
    font-size: 15px;
    font-weight: 800;
    color: #e2e8f0;
  }}
</style>
</head>
<body>
  <div class="hero">
    <div class="hero-copy">
      <div class="kicker">{html.escape(kicker)}</div>
      <h1 class="headline">{html.escape(content.headline)}</h1>
    </div>
    <div class="hero-art">{focal_svg}</div>
  </div>

  <div class="middle-grid">
    <div class="card">
      <div class="section-label">{html.escape(signs_heading)}</div>
      <ul>{signs_items}</ul>
    </div>

    <div class="action-box">
      <div class="action-label">{html.escape(action_heading)}</div>
      <p class="action-text">{html.escape(content.safety_action)}</p>
    </div>
  </div>

  <div class="footer">
    <div class="guidance-label">{html.escape(guidance_heading)}</div>
    <p class="guidance-text">{html.escape(content.official_guidance)}</p>
    <div class="brand-row">
      <span>ScamAware</span>
      <span>{html.escape(content.branding)}</span>
    </div>
  </div>
</body>
</html>"""


async def render_poster_assets(
    content: PosterContent,
    language: Literal["en", "hi"],
    output_dir: Path,
) -> tuple[Path, Path]:
    """Render static awareness poster to both PNG and A4 PDF."""
    output_dir.mkdir(parents=True, exist_ok=True)
    png_path = output_dir / "poster.png"
    pdf_path = output_dir / "poster.pdf"

    png_html = _build_poster_html(content, language, for_pdf=False)
    pdf_html = _build_poster_html(content, language, for_pdf=True)

    await asyncio.gather(
        render_html_to_png(
            html_content=png_html,
            output_png=png_path,
            width=POSTER_WIDTH,
            height=POSTER_HEIGHT,
        ),
        render_html_to_pdf(
            html_content=pdf_html,
            output_pdf=pdf_path,
        ),
    )
    return png_path, pdf_path
