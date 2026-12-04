"""Poster renderer: converts PosterContent JSON to PNG and A4 PDF."""

import html
from pathlib import Path
from typing import Literal

from models.generate import PosterContent
from services.renderers.browser_renderer import render_html_to_pdf, render_html_to_png

POSTER_WIDTH = 1080
POSTER_HEIGHT = 1350


def _build_poster_html(
    content: PosterContent,
    language: Literal["en", "hi"],
    for_pdf: bool = False,
) -> str:
    """Build self-contained high-contrast HTML for PNG or A4 PDF poster."""
    kicker = (
        "जन साइबर सुरक्षा चेतावनी"
        if language == "hi"
        else "PUBLIC CYBER-SAFETY ALERT"
    )
    signs_heading = "चेतावनी के संकेत" if language == "hi" else "WARNING SIGNS"
    action_heading = "सुरक्षा कदम" if language == "hi" else "RECOMMENDED SAFE ACTION"
    guidance_heading = (
        "आधिकारिक रिपोर्टिंग सहायता"
        if language == "hi"
        else "OFFICIAL CYBER-SAFETY GUIDANCE"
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
        body_dimensions = "width: 210mm; min-height: 297mm; padding: 14mm;"
        headline_size = "26pt"
        text_size = "12.5pt"
        pad_card = "16pt 18pt"
    else:
        page_rule = ""
        body_dimensions = (
            f"width: {POSTER_WIDTH}px; height: {POSTER_HEIGHT}px; padding: 48px;"
        )
        headline_size = "46px"
        text_size = "24px"
        pad_card = "28px 32px"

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
    {body_dimensions}
    background: #f1f5f9;
    color: #0f172a;
    font-family: "Nirmala UI", "Segoe UI", system-ui, sans-serif;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 20px;
    overflow: hidden;
  }}
  .hero {{
    background: linear-gradient(135deg, #991b1b 0%, #312e81 65%, #0f172a 100%);
    color: #ffffff;
    border-radius: 22px;
    padding: {pad_card};
    box-shadow: 0 12px 30px rgba(15, 23, 42, 0.18);
  }}
  .kicker {{
    display: inline-block;
    padding: 6px 14px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.35);
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.08em;
    margin-bottom: 14px;
  }}
  .headline {{
    font-size: {headline_size};
    line-height: 1.24;
    font-weight: 800;
  }}
  .card {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 20px;
    padding: {pad_card};
  }}
  .section-label {{
    font-size: 14px;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: #b45309;
    margin-bottom: 14px;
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
    gap: 14px;
    font-size: {text_size};
    line-height: 1.38;
    color: #1e293b;
    font-weight: 500;
  }}
  .num {{
    flex-shrink: 0;
    width: 34px;
    height: 34px;
    border-radius: 999px;
    background: #fef3c7;
    color: #92400e;
    border: 1px solid #f59e0b;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 16px;
  }}
  .action-box {{
    background: #ecfdf5;
    border: 2px solid #10b981;
    border-radius: 20px;
    padding: {pad_card};
  }}
  .action-label {{
    font-size: 14px;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: #047857;
    margin-bottom: 8px;
  }}
  .action-text {{
    font-size: {text_size};
    line-height: 1.4;
    font-weight: 700;
    color: #064e3b;
  }}
  .footer {{
    background: #0f172a;
    color: #f8fafc;
    border-radius: 20px;
    padding: {pad_card};
    display: flex;
    flex-direction: column;
    gap: 12px;
  }}
  .guidance-label {{
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: #93c5fd;
  }}
  .guidance-text {{
    font-size: 18px;
    line-height: 1.42;
    color: #e2e8f0;
    font-weight: 500;
  }}
  .brand-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1px solid rgba(255, 255, 255, 0.16);
    padding-top: 10px;
    font-size: 16px;
    font-weight: 700;
    color: #c7d2fe;
  }}
</style>
</head>
<body>
  <div class="hero">
    <div class="kicker">{html.escape(kicker)}</div>
    <h1 class="headline">{html.escape(content.headline)}</h1>
  </div>

  <div class="card">
    <div class="section-label">{html.escape(signs_heading)}</div>
    <ul>{signs_items}</ul>
  </div>

  <div class="action-box">
    <div class="action-label">{html.escape(action_heading)}</div>
    <p class="action-text">{html.escape(content.safety_action)}</p>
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

    await render_html_to_png(
        html_content=png_html,
        output_png=png_path,
        width=POSTER_WIDTH,
        height=POSTER_HEIGHT,
    )
    await render_html_to_pdf(
        html_content=pdf_html,
        output_pdf=pdf_path,
    )
    return png_path, pdf_path
