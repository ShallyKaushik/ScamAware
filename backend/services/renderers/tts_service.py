"""Local English and Hindi Text-to-Speech helper using Windows SAPI5 and eSpeak-NG."""

import asyncio
import os
import shutil
import subprocess
import sys
import wave
from pathlib import Path
from typing import Literal

from services.renderers.browser_renderer import MediaRenderError


def resolve_espeak_executable() -> str | None:
    """Locate espeak-ng binary on PATH or standard Windows install paths."""
    env_bin = os.getenv("ESPEAK_NG_BIN")
    if env_bin and os.path.isfile(env_bin):
        return env_bin

    found = shutil.which("espeak-ng")
    if found:
        return found

    candidates = [
        r"C:\Program Files\eSpeak NG\espeak-ng.exe",
        r"C:\Program Files (x86)\eSpeak NG\espeak-ng.exe",
    ]
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate
    return None


def get_wav_duration(wav_path: Path) -> float:
    """Return exact duration of a WAV audio file in seconds."""
    with wave.open(str(wav_path), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        if rate <= 0:
            return 0.0
        return frames / float(rate)


def _synthesize_sapi5(text: str, wav_path: Path) -> None:
    """Synthesize English speech locally using Windows System.Speech SAPI5."""
    if sys.platform != "win32" or not shutil.which("powershell"):
        raise MediaRenderError("Windows SAPI5 is only available on Windows.")

    escaped_path = str(wav_path.resolve()).replace("'", "''")
    ps_script = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$s.Rate = 1; "
        f"$s.SetOutputToWaveFile('{escaped_path}'); "
        "$text = [Console]::In.ReadToEnd(); "
        "$s.Speak($text); "
        "$s.Dispose()"
    )
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            input=text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=45,
            check=False,
        )
    except (subprocess.TimeoutExpired, OSError) as exc:
        raise MediaRenderError("Windows SAPI5 TTS failed or timed out.") from exc
    if result.returncode != 0 or not wav_path.is_file() or wav_path.stat().st_size == 0:
        raise MediaRenderError(
            f"Windows SAPI5 TTS failed: {result.stderr.strip()}"
        )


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

    if language == "hi":
        if not espeak_bin:
            raise MediaRenderError(
                "eSpeak-NG is required for local Hindi TTS and was not found on this system."
            )
        await asyncio.to_thread(_synthesize_espeak, espeak_bin, text, "hi", output_wav)
        return output_wav, get_wav_duration(output_wav), "eSpeak-NG (hi)"

    # English: prefer natural Windows SAPI5 voice on Windows, fall back to eSpeak-NG
    try:
        await asyncio.to_thread(_synthesize_sapi5, text, output_wav)
        return output_wav, get_wav_duration(output_wav), "Windows SAPI5 (en-US)"
    except MediaRenderError:
        if not espeak_bin:
            raise
        await asyncio.to_thread(_synthesize_espeak, espeak_bin, text, "en", output_wav)
        return output_wav, get_wav_duration(output_wav), "eSpeak-NG (en)"
