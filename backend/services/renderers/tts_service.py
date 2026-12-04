"""Cross-platform English and Hindi Text-to-Speech helper using eSpeak-NG."""

import asyncio
import os
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Literal

from services.renderers.browser_renderer import MediaRenderError


def resolve_espeak_executable() -> str:
    """Locate espeak-ng binary via ESPEAK_NG_BIN env var, PATH, or Linux paths."""
    env_bin = (os.getenv("ESPEAK_NG_BIN") or "").strip()
    if env_bin and os.path.isfile(env_bin):
        return env_bin

    for name in ("espeak-ng", "espeak"):
        found = shutil.which(name)
        if found:
            return found

    for linux_path in ("/usr/bin/espeak-ng", "/usr/local/bin/espeak-ng"):
        if os.path.isfile(linux_path):
            return linux_path

    raise MediaRenderError(
        "eSpeak-NG executable not found. Install espeak-ng or set ESPEAK_NG_BIN."
    )


def get_wav_duration(wav_path: Path) -> float:
    """Return exact duration of a WAV audio file in seconds."""
    with wave.open(str(wav_path), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        if rate <= 0:
            return 0.0
        return frames / float(rate)


def _synthesize_espeak(
    espeak_bin: str,
    text: str,
    language: Literal["en", "hi"],
    wav_path: Path,
) -> None:
    """Synthesize English or Hindi speech locally using eSpeak-NG."""
    voice = "hi" if language == "hi" else "en"
    speed = "145" if language == "hi" else "155"
    try:
        result = subprocess.run(
            [espeak_bin, "-v", voice, "-s", speed, "-w", str(wav_path.resolve()), text],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=45,
            check=False,
        )
    except (subprocess.TimeoutExpired, OSError) as exc:
        raise MediaRenderError("eSpeak-NG TTS failed or timed out.") from exc
    if result.returncode != 0 or not wav_path.is_file() or wav_path.stat().st_size == 0:
        raise MediaRenderError(
            f"eSpeak-NG TTS failed: {result.stderr.strip()}"
        )


async def synthesize_speech_wav(
    text: str,
    language: Literal["en", "hi"],
    output_wav: Path,
) -> tuple[Path, float, str]:
    """Generate a local WAV voiceover file and return (path, duration_s, engine_name)."""
    espeak_bin = resolve_espeak_executable()
    await asyncio.to_thread(_synthesize_espeak, espeak_bin, text, language, output_wav)
    return output_wav, get_wav_duration(output_wav), f"eSpeak-NG ({language})"
