"""Local headless browser rendering helper with isolated profile dirs for EN/HI PNG and A4 PDF."""

import asyncio
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


class MediaRenderError(RuntimeError):
    """Raised when local media rendering (Browser/FFmpeg/TTS) fails."""


def resolve_browser_executable() -> str:
    """Locate Google Chrome, Chromium, or Microsoft Edge on the local machine."""
    env_bin = os.getenv("BROWSER_RENDER_BIN")
    if env_bin and os.path.isfile(env_bin):
        return env_bin

    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path

    for name in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found

    raise MediaRenderError(
        "No Chromium-based browser (Chrome, Chromium, or Edge) was found for text layout rendering."
    )


def _run_browser_command(args: list[str]) -> None:
    """Execute a headless browser command synchronously and verify success."""
    try:
        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    except (subprocess.TimeoutExpired, OSError) as exc:
        raise MediaRenderError("Headless browser render failed or timed out.") from exc

    if result.returncode != 0:
        raise MediaRenderError(
            f"Headless browser render failed (exit {result.returncode}): {result.stderr.strip()}"
        )


async def _render_with_browser(
    html_content: str,
    output_file: Path,
    extra_args: list[str],
    output_label: str,
) -> Path:
    """Write temporary HTML, run headless browser in an isolated profile, and verify output."""
    browser = resolve_browser_executable()
    html_path = output_file.with_suffix(f".{output_label.lower()}.html")
    html_path.write_text(html_content, encoding="utf-8")

    file_uri = html_path.resolve().as_uri()
    with tempfile.TemporaryDirectory(prefix="scamaware_browser_") as profile_dir:
        args = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-first-run",
            "--disable-extensions",
            "--disable-background-networking",
            f"--user-data-dir={profile_dir}",
            *extra_args,
            file_uri,
        ]
        try:
            await asyncio.to_thread(_run_browser_command, args)
        finally:
            html_path.unlink(missing_ok=True)

    if not output_file.is_file() or output_file.stat().st_size == 0:
        raise MediaRenderError(f"Failed to generate {output_label} output: {output_file.name}")
    return output_file


async def render_html_to_png(
    html_content: str,
    output_png: Path,
    width: int,
    height: int,
    transparent: bool = False,
) -> Path:
    """Render an HTML document to a PNG image at exact pixel dimensions."""
    args = [
        "--hide-scrollbars",
        f"--window-size={width},{height}",
        "--force-device-scale-factor=1",
    ]
    if transparent:
        args.append("--default-background-color=00000000")
    args.append(f"--screenshot={output_png.resolve()}")
    return await _render_with_browser(html_content, output_png, args, "PNG")


async def render_html_to_pdf(html_content: str, output_pdf: Path) -> Path:
    """Render an HTML document to an A4 PDF file."""
    args = [
        "--no-pdf-header-footer",
        f"--print-to-pdf={output_pdf.resolve()}",
    ]
    return await _render_with_browser(html_content, output_pdf, args, "PDF")
