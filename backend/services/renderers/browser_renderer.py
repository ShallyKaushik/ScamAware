"""Local headless browser rendering helper for crisp EN/HI PNG and A4 PDF output."""

import asyncio
import os
import shutil
import subprocess
from pathlib import Path


class MediaRenderError(RuntimeError):
    """Raised when local media rendering (Edge/FFmpeg/TTS) fails."""


def resolve_browser_executable() -> str:
    """Locate Microsoft Edge or Google Chrome on the local machine."""
    env_bin = os.getenv("BROWSER_RENDER_BIN")
    if env_bin and os.path.isfile(env_bin):
        return env_bin

    for name in ("msedge", "chrome", "google-chrome", "chromium"):
        found = shutil.which(name)
        if found:
            return found

    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path

    raise MediaRenderError(
        "No Chromium-based browser (Microsoft Edge or Chrome) was found for text layout rendering."
    )


def _run_browser_command(args: list[str]) -> None:
    """Execute a headless browser command synchronously and verify success."""
    result = subprocess.run(
        args,
        capture_output=True,
        text=True,
        timeout=45,
        check=False,
    )
    if result.returncode != 0:
        raise MediaRenderError(
            f"Headless browser render failed (exit {result.returncode}): {result.stderr.strip()}"
        )


async def render_html_to_png(
    html_content: str,
    output_png: Path,
    width: int,
    height: int,
) -> Path:
    """Render an HTML document to a PNG image at exact pixel dimensions."""
    browser = resolve_browser_executable()
    html_path = output_png.with_suffix(".html")
    html_path.write_text(html_content, encoding="utf-8")

    file_uri = html_path.resolve().as_uri()
    args = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        f"--window-size={width},{height}",
        "--force-device-scale-factor=1",
        f"--screenshot={output_png.resolve()}",
        file_uri,
    ]
    try:
        await asyncio.to_thread(_run_browser_command, args)
    finally:
        html_path.unlink(missing_ok=True)

    if not output_png.is_file() or output_png.stat().st_size == 0:
        raise MediaRenderError(f"Failed to generate PNG output: {output_png.name}")
    return output_png


async def render_html_to_pdf(html_content: str, output_pdf: Path) -> Path:
    """Render an HTML document to an A4 PDF file."""
    browser = resolve_browser_executable()
    html_path = output_pdf.with_suffix(".pdf.html")
    html_path.write_text(html_content, encoding="utf-8")

    file_uri = html_path.resolve().as_uri()
    args = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={output_pdf.resolve()}",
        file_uri,
    ]
    try:
        await asyncio.to_thread(_run_browser_command, args)
    finally:
        html_path.unlink(missing_ok=True)

    if not output_pdf.is_file() or output_pdf.stat().st_size == 0:
        raise MediaRenderError(f"Failed to generate PDF output: {output_pdf.name}")
    return output_pdf
