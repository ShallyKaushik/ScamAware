"""Upgraded 9:16 Reel renderer: dynamic scenes, SVG storytelling, kinetic captions, and xfade transitions."""

import asyncio
import html
import math
import os
import shutil
import subprocess
from pathlib import Path
from typing import Literal

from PIL import Image, ImageDraw

from models.generate import ReelContent, ReelScene
from services.renderers.browser_renderer import MediaRenderError, render_html_to_png
from services.renderers.tts_service import synthesize_speech_wav
from services.renderers.visual_assets import (
    classify_scam_theme,
    get_category_svg,
    get_story_svg,
)

REEL_WIDTH = 1080
REEL_HEIGHT = 1920
REEL_FPS = 24
CAPTION_HEIGHT = 360
TRANSITION_SECONDS = 0.30
MIN_REEL_SECONDS = 15.0
MAX_REEL_SECONDS = 45.0

SCENE_ROLES: list[Literal["hook", "trap", "redflag", "shield", "verify", "report"]] = [
    "hook",
    "trap",
    "redflag",
    "shield",
    "verify",
    "report",
]
XFADE_TYPES = ("slideup", "smoothleft", "wipeup", "fade", "smoothup")


def resolve_ffmpeg_executable() -> str:
    """Locate ffmpeg binary via FFMPEG_BIN env var, PATH, or standard Linux paths."""
    env_bin = (os.getenv("FFMPEG_BIN") or "").strip()
    if env_bin and os.path.isfile(env_bin):
        return env_bin

    found = shutil.which("ffmpeg")
    if found:
        return found

    for linux_path in ("/usr/bin/ffmpeg", "/usr/local/bin/ffmpeg"):
        if os.path.isfile(linux_path):
            return linux_path

    raise MediaRenderError(
        "FFmpeg executable not found. Install ffmpeg or set the FFMPEG_BIN environment variable."
    )


def _scene_role_for_index(scene_number: int, total_scenes: int) -> str:
    if scene_number == 1:
        return "hook"
    if scene_number == total_scenes:
        return "report"
    middle_roles = ("trap", "redflag", "shield", "verify")
    return middle_roles[(scene_number - 2) % len(middle_roles)]


def _build_scene_card_html(
    scene: ReelScene,
    total_scenes: int,
    scam_category: str,
    opening_hook: str,
    official_guidance: str,
    branding: str,
    language: Literal["en", "hi"],
) -> str:
    """Build one 1080x1920 scene card fragment for batched grid rendering."""
    role = _scene_role_for_index(scene.scene_number, total_scenes)
    theme = classify_scam_theme(scam_category, opening_hook)

    role_labels_en = {
        "hook": "SCAM ALERT · STOP & CHECK",
        "trap": "HOW THE SCAM WORKS",
        "redflag": "WARNING INDICATOR",
        "shield": "SAFETY RULE",
        "verify": "VERIFY INDEPENDENTLY",
        "report": "REPORT & STAY PROTECTED",
    }
    role_labels_hi = {
        "hook": "सावधान · तुरंत जांचें",
        "trap": "जाल कैसे बिछाया जाता है",
        "redflag": "चेतावनी संकेत",
        "shield": "सुरक्षा नियम",
        "verify": "सही पुष्टि करें",
        "report": "रिपोर्ट करें और सुरक्षित रहें",
    }
    badge = role_labels_hi[role] if language == "hi" else role_labels_en[role]

    backgrounds = {
        "hook": "radial-gradient(circle at 80% 20%, #991b1b 0%, #0f172a 58%, #090d16 100%)",
        "trap": "linear-gradient(155deg, #0f172a 0%, #1e293b 55%, #0f2942 100%)",
        "redflag": "radial-gradient(circle at 20% 25%, #92400e 0%, #1e1b4b 55%, #0f172a 100%)",
        "shield": "linear-gradient(160deg, #022c22 0%, #064e3b 50%, #0f172a 100%)",
        "verify": "linear-gradient(160deg, #0f2942 0%, #1d4ed8 55%, #0f172a 100%)",
        "report": "linear-gradient(165deg, #0f172a 0%, #0f2942 65%, #064e3b 100%)",
    }
    bg = backgrounds[role]

    if role == "hook":
        svg = get_category_svg(theme, size=280)
        main_block = f"""
        <div class="hook-stage">
          <div class="svg-center">{svg}</div>
          <div class="kinetic-hook">{html.escape(opening_hook)}</div>
          <div class="story-sub">{html.escape(scene.visual_cue)}</div>
        </div>"""
    elif role == "trap":
        svg = get_story_svg("trap", size=210)
        sender_tag = "अज्ञात प्रेषक • संदिग्ध संदेश" if language == "hi" else "UNKNOWN SENDER • SUSPICIOUS MESSAGE"
        main_block = f"""
        <div class="trap-stage">
          <div class="svg-center">{svg}</div>
          <div class="phone-mock">
            <div class="phone-head">{html.escape(sender_tag)}</div>
            <div class="phone-body">{html.escape(scene.visual_cue)}</div>
          </div>
        </div>"""
    elif role == "report":
        svg = get_story_svg("report", size=200)
        main_block = f"""
        <div class="report-stage">
          <div class="svg-center">{svg}</div>
          <div class="report-grid">
            <div class="report-tile"><span class="rt-big">1930</span><span class="rt-sub">Helpline</span></div>
            <div class="report-tile"><span class="rt-big">cybercrime.gov.in</span><span class="rt-sub">Portal</span></div>
            <div class="report-tile"><span class="rt-big">Chakshu</span><span class="rt-sub">Sanchar Saathi</span></div>
          </div>
          <div class="guidance-card">{html.escape(official_guidance)}</div>
        </div>"""
    else:
        svg = get_story_svg(role, size=240)
        main_block = f"""
        <div class="story-stage">
          <div class="svg-center">{svg}</div>
          <div class="story-card">{html.escape(scene.visual_cue)}</div>
        </div>"""

    return f"""
  <article class="scene-card" style="background: {bg};">
    <div class="top-bar">
      <span class="badge">{html.escape(badge)}</span>
      <span class="brand-top">{html.escape(branding)}</span>
    </div>
    {main_block}
  </article>"""


def _build_scenes_sheet_html(
    content: ReelContent,
    language: Literal["en", "hi"],
    cols: int,
    rows: int,
) -> str:
    """Build a single HTML sheet containing all 1080x1920 scenes in a grid."""
    total_scenes = len(content.scenes)
    cards_html = "".join(
        _build_scene_card_html(
            scene=scene,
            total_scenes=total_scenes,
            scam_category=content.scam_category,
            opening_hook=content.opening_hook,
            official_guidance=content.official_guidance,
            branding=content.branding,
            language=language,
        )
        for scene in content.scenes
    )
    sheet_w = cols * REEL_WIDTH
    sheet_h = rows * REEL_HEIGHT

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
    grid-template-columns: repeat({cols}, {REEL_WIDTH}px);
    grid-template-rows: repeat({rows}, {REEL_HEIGHT}px);
    font-family: "Noto Sans Devanagari", "Noto Sans", "Lohit Devanagari", "Nirmala UI", "Segoe UI", "DejaVu Sans", system-ui, sans-serif;
  }}
  .scene-card {{
    width: {REEL_WIDTH}px;
    height: {REEL_HEIGHT}px;
    overflow: hidden;
    color: #f8fafc;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 90px 64px 420px 64px;
  }}
  .top-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .badge {{
    padding: 12px 22px;
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.28);
    font-size: 22px;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: #ffffff;
  }}
  .brand-top {{
    font-size: 22px;
    font-weight: 700;
    color: #cbd5e1;
  }}
  .svg-center {{
    display: flex;
    justify-content: center;
    margin-bottom: 18px;
  }}
  .hook-stage, .trap-stage, .story-stage, .report-stage {{
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 28px;
    flex: 1;
  }}
  .kinetic-hook {{
    font-size: 56px;
    line-height: 1.22;
    font-weight: 800;
    color: #fef08a;
    text-align: center;
    text-shadow: 0 6px 24px rgba(0, 0, 0, 0.45);
  }}
  .story-sub {{
    font-size: 30px;
    line-height: 1.4;
    color: #e2e8f0;
    text-align: center;
    padding: 0 18px;
  }}
  .phone-mock {{
    background: #ffffff;
    color: #0f172a;
    border-radius: 24px;
    overflow: hidden;
    border: 4px solid #60a5fa;
    box-shadow: 0 24px 48px rgba(0, 0, 0, 0.45);
  }}
  .phone-head {{
    background: #991b1b;
    color: #ffffff;
    padding: 16px 28px;
    font-size: 20px;
    font-weight: 800;
    letter-spacing: 0.06em;
  }}
  .phone-body {{
    padding: 34px 30px;
    font-size: 34px;
    line-height: 1.42;
    font-weight: 600;
  }}
  .story-card {{
    background: rgba(15, 23, 42, 0.72);
    border: 2px solid rgba(255, 255, 255, 0.28);
    border-radius: 24px;
    padding: 38px 40px;
    font-size: 36px;
    line-height: 1.42;
    text-align: center;
    font-weight: 600;
    color: #f8fafc;
  }}
  .report-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
  }}
  .report-tile {{
    background: #ffffff;
    color: #0f172a;
    border-radius: 16px;
    padding: 22px 14px;
    text-align: center;
    display: flex;
    flex-direction: column;
    gap: 6px;
    border-top: 8px solid #1d4ed8;
  }}
  .rt-big {{
    font-size: 28px;
    font-weight: 800;
    color: #0f2942;
    word-break: break-word;
  }}
  .rt-sub {{
    font-size: 18px;
    font-weight: 700;
    color: #475569;
    text-transform: uppercase;
  }}
  .guidance-card {{
    background: rgba(6, 78, 59, 0.85);
    border: 2px solid #34d399;
    border-radius: 18px;
    padding: 24px 28px;
    font-size: 24px;
    line-height: 1.42;
    color: #ecfdf5;
    text-align: center;
    font-weight: 600;
  }}
</style>
</head>
<body>{cards_html}</body>
</html>"""


def _build_captions_sheet_html(
    scenes: list[ReelScene],
    language: Literal["en", "hi"],
) -> str:
    """Build a single transparent vertical strip containing all kinetic captions."""
    total = len(scenes)
    cells: list[str] = []
    for scene in scenes:
        accent = "#dc2626" if scene.scene_number == 1 else ("#059669" if scene.scene_number >= 5 else "#2563eb")
        cells.append(
            f'<div class="cap-cell"><div class="pill" style="border-left: 14px solid {accent};">'
            f'<div class="text">{html.escape(scene.caption)}</div></div></div>'
        )
    sheet_h = total * CAPTION_HEIGHT
    return f"""<!doctype html>
<html lang="{language}">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {REEL_WIDTH}px;
    height: {sheet_h}px;
    overflow: hidden;
    background: transparent;
    display: flex;
    flex-direction: column;
    font-family: "Noto Sans Devanagari", "Noto Sans", "Lohit Devanagari", "Nirmala UI", "Segoe UI", "DejaVu Sans", system-ui, sans-serif;
  }}
  .cap-cell {{
    width: {REEL_WIDTH}px;
    height: {CAPTION_HEIGHT}px;
    background: transparent;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px 64px;
  }}
  .pill {{
    width: 100%;
    background: #ffffff;
    color: #0f172a;
    border-radius: 22px;
    padding: 30px 38px;
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.45);
    text-align: center;
  }}
  .text {{
    font-size: 46px;
    line-height: 1.25;
    font-weight: 800;
    color: #0f172a;
  }}
</style>
</head>
<body>{"".join(cells)}</body>
</html>"""


def _split_scenes_and_captions(
    scenes_sheet: Path,
    captions_sheet: Path,
    scene_numbers: list[int],
    cols: int,
    output_dir: Path,
) -> tuple[list[Path], list[Path]]:
    """Slice scene grid and transparent caption strip into individual PNGs and draw progress bars."""
    total_scenes = len(scene_numbers)
    scene_pngs: list[Path] = []
    caption_pngs: list[Path] = []

    margin = 44
    gap = 12
    bar_y1, bar_y2 = 34, 46
    total_w = REEL_WIDTH - 2 * margin - gap * (total_scenes - 1)
    seg_w = total_w / total_scenes

    with Image.open(scenes_sheet) as simg:
        rgb_sheet = simg.convert("RGB")
        for idx, snum in enumerate(scene_numbers):
            col = idx % cols
            row = idx // cols
            box = (
                col * REEL_WIDTH,
                row * REEL_HEIGHT,
                (col + 1) * REEL_WIDTH,
                (row + 1) * REEL_HEIGHT,
            )
            canvas = rgb_sheet.crop(box)
            draw = ImageDraw.Draw(canvas)
            for b_idx in range(total_scenes):
                x1 = int(margin + b_idx * (seg_w + gap))
                x2 = int(x1 + seg_w)
                fill_color = (96, 165, 250) if b_idx < snum else (71, 85, 105)
                draw.rounded_rectangle((x1, bar_y1, x2, bar_y2), radius=6, fill=fill_color)
            out_png = output_dir / f"_scene_{snum}.png"
            canvas.save(out_png, format="PNG")
            scene_pngs.append(out_png)

    with Image.open(captions_sheet) as cimg:
        rgba_sheet = cimg.convert("RGBA")
        for idx, snum in enumerate(scene_numbers):
            box = (0, idx * CAPTION_HEIGHT, REEL_WIDTH, (idx + 1) * CAPTION_HEIGHT)
            out_cap = output_dir / f"_caption_{snum}.png"
            rgba_sheet.crop(box).save(out_cap, format="PNG")
            caption_pngs.append(out_cap)

    return scene_pngs, caption_pngs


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
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=45, check=False)
    except subprocess.TimeoutExpired as exc:
        raise MediaRenderError("FFmpeg audio normalization timed out.") from exc
    if res.returncode != 0:
        raise MediaRenderError(f"FFmpeg audio normalization failed: {res.stderr.strip()}")


def _concat_wav_files(
    ffmpeg_bin: str,
    wav_files: list[Path],
    output_wav: Path,
) -> None:
    """Concatenate normalized scene audio tracks cleanly."""
    list_file = output_wav.with_suffix(".audio.txt")
    list_file.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in wav_files),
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
            "-c",
            "copy",
            str(output_wav),
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=45, check=False)
        except subprocess.TimeoutExpired as exc:
            raise MediaRenderError("FFmpeg audio concatenation timed out.") from exc
        if res.returncode != 0:
            raise MediaRenderError(f"FFmpeg audio concat failed: {res.stderr.strip()}")
    finally:
        list_file.unlink(missing_ok=True)


def _render_animated_scene_clip(
    ffmpeg_bin: str,
    scene_png: Path,
    caption_png: Path,
    duration: float,
    output_mp4: Path,
) -> None:
    """Animate scene zoom + slide-up kinetic caption overlay at low memory."""
    frames = max(1, int(round(duration * REEL_FPS)))
    filter_complex = (
        f"[0:v]scale=1160:2062:force_original_aspect_ratio=increase,"
        f"crop=1160:2062,"
        f"zoompan=z='min(zoom+0.0004,1.035)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s={REEL_WIDTH}x{REEL_HEIGHT}:fps={REEL_FPS}[bg];"
        f"[1:v]format=rgba[cap];"
        f"[bg][cap]overlay=x=0:y='H-{CAPTION_HEIGHT + 50}+max(0,(0.32-t)*450)',"
        f"fade=t=in:st=0:d=0.25[v]"
    )
    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        str(scene_png),
        "-loop",
        "1",
        "-t",
        f"{duration:.3f}",
        "-i",
        str(caption_png),
        "-filter_complex",
        filter_complex,
        "-map",
        "[v]",
        "-r",
        str(REEL_FPS),
        "-t",
        f"{duration:.3f}",
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-crf",
        "18",
        "-threads",
        "2",
        "-pix_fmt",
        "yuv420p",
        str(output_mp4),
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=90, check=False)
    except subprocess.TimeoutExpired as exc:
        raise MediaRenderError("FFmpeg scene encoding timed out.") from exc
    if res.returncode != 0:
        raise MediaRenderError(f"FFmpeg scene encoding failed: {res.stderr.strip()}")


def _xfade_and_mux_reel(
    ffmpeg_bin: str,
    scene_mp4s: list[Path],
    scene_durations: list[float],
    audio_wav: Path,
    output_mp4: Path,
) -> None:
    """Join animated scene clips using xfade transitions and mux synced TTS audio."""
    inputs: list[str] = []
    for mp4 in scene_mp4s:
        inputs.extend(["-i", str(mp4)])
    audio_idx = len(scene_mp4s)
    inputs.extend(["-i", str(audio_wav)])

    if len(scene_mp4s) == 1:
        filter_complex = "[0:v]null[vout]"
    else:
        filters: list[str] = []
        current_label = "[0:v]"
        cumulative = 0.0
        for idx in range(len(scene_mp4s) - 1):
            cumulative += scene_durations[idx]
            offset = max(0.1, cumulative)
            trans = XFADE_TYPES[idx % len(XFADE_TYPES)]
            out_label = "[vout]" if idx == len(scene_mp4s) - 2 else f"[vx{idx}]"
            filters.append(
                f"{current_label}[{idx + 1}:v]xfade=transition={trans}:"
                f"duration={TRANSITION_SECONDS:.2f}:offset={offset:.3f}{out_label}"
            )
            current_label = out_label
        filter_complex = ";".join(filters)

    cmd = [
        ffmpeg_bin,
        "-y",
        *inputs,
        "-filter_complex",
        filter_complex,
        "-map",
        "[vout]",
        "-map",
        f"{audio_idx}:a",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-threads",
        "2",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-movflags",
        "+faststart",
        "-shortest",
        str(output_mp4),
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=False)
    except subprocess.TimeoutExpired as exc:
        raise MediaRenderError("FFmpeg reel transition mux timed out.") from exc
    if res.returncode != 0:
        raise MediaRenderError(f"FFmpeg reel transition mux failed: {res.stderr.strip()}")


async def render_reel_assets(
    content: ReelContent,
    language: Literal["en", "hi"],
    output_dir: Path,
) -> tuple[Path, float, str]:
    """Render a dynamic 9:16 MP4 reel with batched browser sheets, concurrent FFmpeg, and TTS."""
    output_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg_bin = resolve_ffmpeg_executable()

    temp_files: list[Path] = []
    try:
        total_scenes = len(content.scenes)
        cols = min(total_scenes, 3)
        rows = math.ceil(total_scenes / cols)

        scenes_sheet = output_dir / "_scenes_sheet.png"
        captions_sheet = output_dir / "_captions_sheet.png"
        raw_wavs = [output_dir / f"_scene_{s.scene_number}_raw.wav" for s in content.scenes]
        temp_files.extend([scenes_sheet, captions_sheet, *raw_wavs])

        scenes_html = _build_scenes_sheet_html(content, language, cols=cols, rows=rows)
        captions_html = _build_captions_sheet_html(content.scenes, language)

        tts_tasks = [
            synthesize_speech_wav(text=scene.voiceover, language=language, output_wav=raw_wav)
            for scene, raw_wav in zip(content.scenes, raw_wavs)
        ]
        tts_results, _, _ = await asyncio.gather(
            asyncio.gather(*tts_tasks),
            render_html_to_png(
                html_content=scenes_html,
                output_png=scenes_sheet,
                width=cols * REEL_WIDTH,
                height=rows * REEL_HEIGHT,
            ),
            render_html_to_png(
                html_content=captions_html,
                output_png=captions_sheet,
                width=REEL_WIDTH,
                height=total_scenes * CAPTION_HEIGHT,
                transparent=True,
            ),
        )

        raw_audio_durations = [dur for _, dur, _ in tts_results]
        tts_engine = tts_results[0][2] if tts_results else "local-tts"

        scene_pngs, caption_pngs = await asyncio.to_thread(
            _split_scenes_and_captions,
            scenes_sheet,
            captions_sheet,
            [s.scene_number for s in content.scenes],
            cols,
            output_dir,
        )
        temp_files.extend([*scene_pngs, *caption_pngs])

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

        clip_sem = asyncio.Semaphore(3)
        norm_wavs = [output_dir / f"_scene_{i}_norm.wav" for i in range(1, total_scenes + 1)]
        scene_mp4s = [output_dir / f"_scene_{i}.mp4" for i in range(1, total_scenes + 1)]
        temp_files.extend([*norm_wavs, *scene_mp4s])

        async def _build_clip(idx: int, raw_wav: Path, s_png: Path, c_png: Path, audio_dur: float) -> None:
            norm_wav = norm_wavs[idx - 1]
            scene_mp4 = scene_mp4s[idx - 1]
            clip_dur = audio_dur + (TRANSITION_SECONDS if idx < total_scenes else 0.0)
            async with clip_sem:
                await asyncio.gather(
                    asyncio.to_thread(
                        _normalize_audio_segment,
                        ffmpeg_bin,
                        raw_wav,
                        norm_wav,
                        audio_dur,
                        tempo_factor,
                    ),
                    asyncio.to_thread(
                        _render_animated_scene_clip,
                        ffmpeg_bin,
                        s_png,
                        c_png,
                        clip_dur,
                        scene_mp4,
                    ),
                )

        await asyncio.gather(
            *[
                _build_clip(idx, raw_wav, s_png, c_png, audio_dur)
                for idx, (raw_wav, s_png, c_png, audio_dur) in enumerate(
                    zip(raw_wavs, scene_pngs, caption_pngs, scene_durations), start=1
                )
            ]
        )

        full_audio = output_dir / "_full_voiceover.wav"
        temp_files.append(full_audio)
        await asyncio.to_thread(_concat_wav_files, ffmpeg_bin, norm_wavs, full_audio)

        output_mp4 = output_dir / "reel.mp4"
        await asyncio.to_thread(
            _xfade_and_mux_reel,
            ffmpeg_bin,
            scene_mp4s,
            scene_durations,
            full_audio,
            output_mp4,
        )
        return output_mp4, round(total_duration, 2), tts_engine
    finally:
        for path in temp_files:
            path.unlink(missing_ok=True)
