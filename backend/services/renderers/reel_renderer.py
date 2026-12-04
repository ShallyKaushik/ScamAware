"""Vertical 9:16 MP4 reel renderer using Pillow compositing, local TTS, and FFmpeg."""

import asyncio
import html
import os
import shutil
import subprocess
from pathlib import Path
from typing import Literal

from PIL import Image, ImageDraw

from models.generate import ReelContent, ReelScene
from services.renderers.browser_renderer import MediaRenderError, render_html_to_png
from services.renderers.tts_service import synthesize_speech_wav

REEL_WIDTH = 1080
REEL_HEIGHT = 1920
REEL_FPS = 24
MIN_REEL_SECONDS = 15.0
MAX_REEL_SECONDS = 45.0


def resolve_ffmpeg_executable() -> str:
    """Locate ffmpeg binary on PATH, env var, or WinGet Gyan.FFmpeg packages."""
    env_bin = os.getenv("FFMPEG_BIN")
    if env_bin and os.path.isfile(env_bin):
        return env_bin

    found = shutil.which("ffmpeg")
    if found:
        return found

    local_appdata = os.getenv("LOCALAPPDATA", "")
    winget_root = Path(local_appdata) / "Microsoft" / "WinGet" / "Packages"
    if winget_root.is_dir():
        for exe in winget_root.glob("Gyan.FFmpeg*/**/ffmpeg.exe"):
            if exe.is_file():
                return str(exe)

    raise MediaRenderError(
        "FFmpeg executable not found. Install FFmpeg or set the FFMPEG_BIN environment variable."
    )


def _build_scene_html(
    scene: ReelScene,
    total_scenes: int,
    opening_hook: str,
    official_guidance: str,
    branding: str,
    language: Literal["en", "hi"],
) -> str:
    """Build 9:16 HTML card for a reel scene with synchronized caption and guidance."""
    scene_label = (
        f"दृश्य {scene.scene_number} / {total_scenes}"
        if language == "hi"
        else f"SCENE {scene.scene_number} OF {total_scenes}"
    )
    hook_label = "मुख्य चेतावनी" if language == "hi" else "SCAM ALERT"

    theme_gradients = [
        "linear-gradient(160deg, #1e1b4b 0%, #7f1d1d 55%, #0f172a 100%)",
        "linear-gradient(160deg, #0f172a 0%, #312e81 60%, #1e293b 100%)",
        "linear-gradient(160deg, #111827 0%, #4c1d95 55%, #0f172a 100%)",
        "linear-gradient(160deg, #0f172a 0%, #065f46 55%, #0f172a 100%)",
        "linear-gradient(160deg, #0f172a 0%, #1d4ed8 55%, #1e1b4b 100%)",
        "linear-gradient(160deg, #1e1b4b 0%, #0f172a 65%, #312e81 100%)",
    ]
    bg = theme_gradients[(scene.scene_number - 1) % len(theme_gradients)]

    hook_block = ""
    if scene.scene_number == 1:
        hook_block = f'<div class="hook">{html.escape(opening_hook)}</div>'

    return f"""<!doctype html>
<html lang="{language}">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {REEL_WIDTH}px;
    height: {REEL_HEIGHT}px;
    overflow: hidden;
    background: {bg};
    color: #f8fafc;
    font-family: "Nirmala UI", "Segoe UI", system-ui, sans-serif;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 96px 68px 80px 68px;
  }}
  .top-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .pill {{
    padding: 12px 24px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.28);
    font-size: 24px;
    font-weight: 700;
    letter-spacing: 0.06em;
  }}
  .brand-top {{
    font-size: 24px;
    font-weight: 700;
    color: #c7d2fe;
  }}
  .middle {{
    display: flex;
    flex-direction: column;
    gap: 36px;
  }}
  .hook {{
    font-size: 52px;
    line-height: 1.28;
    font-weight: 800;
    color: #fef08a;
  }}
  .visual-card {{
    background: rgba(15, 23, 42, 0.58);
    border: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 28px;
    padding: 36px 40px;
    font-size: 32px;
    line-height: 1.45;
    color: #e2e8f0;
  }}
  .caption-box {{
    background: #ffffff;
    color: #0f172a;
    border-radius: 26px;
    padding: 34px 40px;
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.35);
    border-left: 12px solid #4f46e5;
  }}
  .caption-text {{
    font-size: 48px;
    line-height: 1.3;
    font-weight: 800;
    color: #0f172a;
  }}
  .bottom {{
    display: flex;
    flex-direction: column;
    gap: 18px;
    border-top: 1px solid rgba(255, 255, 255, 0.2);
    padding-top: 26px;
  }}
  .guidance {{
    font-size: 23px;
    line-height: 1.4;
    color: #d1fae5;
    font-weight: 600;
  }}
  .brand-footer {{
    font-size: 24px;
    font-weight: 700;
    color: #e0e7ff;
  }}
</style>
</head>
<body>
  <div class="top-row">
    <span class="pill">{html.escape(hook_label)}</span>
    <span class="brand-top">{html.escape(scene_label)}</span>
  </div>

  <div class="middle">
    {hook_block}
    <div class="visual-card">{html.escape(scene.visual_cue)}</div>
    <div class="caption-box">
      <div class="caption-text">{html.escape(scene.caption)}</div>
    </div>
  </div>

  <div class="bottom">
    <div class="guidance">{html.escape(official_guidance)}</div>
    <div class="brand-footer">{html.escape(branding)}</div>
  </div>
</body>
</html>"""


def _decorate_scene_with_pillow(
    png_path: Path,
    scene_index: int,
    total_scenes: int,
) -> None:
    """Use Pillow to draw segmented scene progress bars and subtle framing."""
    with Image.open(png_path) as img:
        canvas = img.convert("RGB")
        if canvas.size != (REEL_WIDTH, REEL_HEIGHT):
            canvas = canvas.resize(
                (REEL_WIDTH, REEL_HEIGHT), Image.Resampling.LANCZOS
            )

    draw = ImageDraw.Draw(canvas)
    margin = 40
    gap = 12
    bar_y1, bar_y2 = 34, 46
    total_w = REEL_WIDTH - 2 * margin - gap * (total_scenes - 1)
    seg_w = total_w / total_scenes

    for idx in range(total_scenes):
        x1 = int(margin + idx * (seg_w + gap))
        x2 = int(x1 + seg_w)
        fill_color = (129, 140, 248) if idx < scene_index else (71, 85, 105)
        draw.rounded_rectangle(
            (x1, bar_y1, x2, bar_y2),
            radius=6,
            fill=fill_color,
        )

    canvas.save(png_path, format="PNG")


def _normalize_audio_segment(
    ffmpeg_bin: str,
    input_wav: Path,
    output_wav: Path,
    target_duration: float,
    tempo_factor: float = 1.0,
) -> None:
    """Pad or speed-fit a WAV clip to an exact duration at 44100 Hz stereo."""
    filters: list[str] = []
    if tempo_factor > 1.01:
        filters.append(f"atempo={min(tempo_factor, 1.35):.3f}")
    filters.append("apad")

    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        str(input_wav),
        "-af",
        ",".join(filters),
        "-t",
        f"{target_duration:.3f}",
        "-ar",
        "44100",
        "-ac",
        "2",
        str(output_wav),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)
    if res.returncode != 0:
        raise MediaRenderError(f"FFmpeg audio normalization failed: {res.stderr.strip()}")


def _render_animated_scene_clip(
    ffmpeg_bin: str,
    scene_png: Path,
    scene_wav: Path,
    duration: float,
    output_mp4: Path,
) -> None:
    """Animate a single scene PNG with smooth zoompan + fade and mux scene audio."""
    frames = max(1, int(round(duration * REEL_FPS)))
    vf = (
        f"scale=2160:3840:force_original_aspect_ratio=increase,"
        f"crop=2160:3840,"
        f"zoompan=z='min(zoom+0.0005,1.04)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s={REEL_WIDTH}x{REEL_HEIGHT}:fps={REEL_FPS},"
        f"fade=t=in:st=0:d=0.35"
    )
    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        str(scene_png),
        "-i",
        str(scene_wav),
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-t",
        f"{duration:.3f}",
        str(output_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
    if res.returncode != 0:
        raise MediaRenderError(
            f"FFmpeg scene encoding failed: {res.stderr.strip()}"
        )


def _concat_scene_clips(
    ffmpeg_bin: str,
    scene_mp4s: list[Path],
    output_mp4: Path,
) -> None:
    """Concatenate animated scene MP4 clips into the final 9:16 reel."""
    list_file = output_mp4.with_suffix(".concat.txt")
    list_file.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in scene_mp4s),
        encoding="utf-8",
    )
    try:
        cmd = [
            ffmpeg_bin,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(list_file),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-movflags",
            "+faststart",
            str(output_mp4),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
        if res.returncode != 0:
            raise MediaRenderError(f"FFmpeg reel concat failed: {res.stderr.strip()}")
    finally:
        list_file.unlink(missing_ok=True)


async def render_reel_assets(
    content: ReelContent,
    language: Literal["en", "hi"],
    output_dir: Path,
) -> tuple[Path, float, str]:
    """Render a vertical 9:16 MP4 reel with synced local TTS and Pillow+FFmpeg animation."""
    output_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg_bin = resolve_ffmpeg_executable()

    temp_files: list[Path] = []
    raw_wavs: list[Path] = []
    raw_audio_durations: list[float] = []
    scene_pngs: list[Path] = []
    tts_engine = "local-tts"

    try:
        total_scenes = len(content.scenes)
        for scene in content.scenes:
            raw_wav = output_dir / f"_scene_{scene.scene_number}_raw.wav"
            temp_files.append(raw_wav)
            _, audio_dur, engine_name = await synthesize_speech_wav(
                text=scene.voiceover,
                language=language,
                output_wav=raw_wav,
            )
            tts_engine = engine_name
            raw_wavs.append(raw_wav)
            raw_audio_durations.append(audio_dur)

            scene_png = output_dir / f"_scene_{scene.scene_number}.png"
            temp_files.append(scene_png)
            scene_html = _build_scene_html(
                scene=scene,
                total_scenes=total_scenes,
                opening_hook=content.opening_hook,
                official_guidance=content.official_guidance,
                branding=content.branding,
                language=language,
            )
            await render_html_to_png(
                html_content=scene_html,
                output_png=scene_png,
                width=REEL_WIDTH,
                height=REEL_HEIGHT,
            )
            await asyncio.to_thread(
                _decorate_scene_with_pillow,
                scene_png,
                scene.scene_number,
                total_scenes,
            )
            scene_pngs.append(scene_png)

        scene_durations = [
            max(float(scene.duration_seconds), dur + 0.45)
            for scene, dur in zip(content.scenes, raw_audio_durations)
        ]
        total_duration = sum(scene_durations)

        tempo_factor = 1.0
        if total_duration > MAX_REEL_SECONDS:
            scale = (MAX_REEL_SECONDS - 0.5) / total_duration
            scene_durations = [max(2.2, d * scale) for d in scene_durations]
            total_duration = sum(scene_durations)
            needed_tempos = [
                dur / max(0.5, target - 0.15)
                for dur, target in zip(raw_audio_durations, scene_durations)
            ]
            tempo_factor = max([1.0] + needed_tempos)
        elif total_duration < MIN_REEL_SECONDS:
            scene_durations[-1] += MIN_REEL_SECONDS - total_duration
            total_duration = sum(scene_durations)

        scene_mp4s: list[Path] = []
        for idx, (raw_wav, scene_png, target_dur) in enumerate(
            zip(raw_wavs, scene_pngs, scene_durations), start=1
        ):
            norm_wav = output_dir / f"_scene_{idx}_norm.wav"
            scene_mp4 = output_dir / f"_scene_{idx}.mp4"
            temp_files.extend([norm_wav, scene_mp4])

            await asyncio.to_thread(
                _normalize_audio_segment,
                ffmpeg_bin,
                raw_wav,
                norm_wav,
                target_dur,
                tempo_factor,
            )
            await asyncio.to_thread(
                _render_animated_scene_clip,
                ffmpeg_bin,
                scene_png,
                norm_wav,
                target_dur,
                scene_mp4,
            )
            scene_mp4s.append(scene_mp4)

        output_mp4 = output_dir / "reel.mp4"
        await asyncio.to_thread(
            _concat_scene_clips, ffmpeg_bin, scene_mp4s, output_mp4
        )
        return output_mp4, round(total_duration, 2), tts_engine
    finally:
        for path in temp_files:
            path.unlink(missing_ok=True)
