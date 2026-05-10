from __future__ import annotations
import logging
import os
import tempfile
from pathlib import Path
from typing import Optional
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from viralreels.models import Script, WordTimestamp

logger = logging.getLogger(__name__)

CAPTION_FONT_SIZE = 68
CAPTION_STROKE = 4
CAPTION_COLOR = (255, 255, 255)
CAPTION_STROKE_COLOR = (0, 0, 0)

W, H = 1080, 1920  # 9:16 Reels


def _get_font(size: int) -> ImageFont.FreeTypeFont:
    for path in [
        "/System/Library/Fonts/Supplemental/Impact.ttf",
        "/usr/share/fonts/truetype/msttcorefonts/Impact.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Arial.ttf",
    ]:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default(size=size)


def render_caption_frame(text: str, width: int = W, height: int = H) -> np.ndarray:
    """Render a transparent caption overlay as RGBA numpy array."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = _get_font(CAPTION_FONT_SIZE)

    # Word-wrap
    max_w = width - 80
    words = text.split()
    lines = []
    current = []
    for word in words:
        test = " ".join(current + [word])
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] > max_w and current:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))

    line_h = CAPTION_FONT_SIZE + 12
    total_h = len(lines) * line_h
    y = height * 0.72 - total_h / 2  # position at 72% down

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        text_w = bbox[2] - bbox[0]
        x = (width - text_w) / 2
        # Stroke
        for dx in range(-CAPTION_STROKE, CAPTION_STROKE + 1):
            for dy in range(-CAPTION_STROKE, CAPTION_STROKE + 1):
                draw.text((x + dx, y + dy), line, font=font, fill=CAPTION_STROKE_COLOR + (255,))
        draw.text((x, y), line, font=font, fill=CAPTION_COLOR + (255,))
        y += line_h

    return np.array(img)


def build_caption_clips(word_timestamps: list[WordTimestamp], video_duration: float):
    """Build MoviePy ImageClips for caption overlays."""
    from moviepy import ImageClip, CompositeVideoClip

    clips = []
    # Group words into caption chunks (~4 words per chunk)
    chunk_size = 4
    for i in range(0, len(word_timestamps), chunk_size):
        chunk = word_timestamps[i : i + chunk_size]
        text = " ".join(w.word for w in chunk)
        start = chunk[0].start
        end = min(chunk[-1].end, video_duration)
        duration = end - start
        if duration <= 0:
            continue
        frame = render_caption_frame(text)
        clip = (
            ImageClip(frame, is_mask=False)
            .with_start(start)
            .with_duration(duration)
        )
        clips.append(clip)
    return clips


def assemble_video(
    broll_paths: list[str],
    audio_path: str,
    word_timestamps: list[WordTimestamp],
    music_path: Optional[str],
    output_path: str,
    fps: int = 30,
    music_duck_db: float = -14,
) -> str:
    """Full assembly pipeline. Returns output_path."""
    from moviepy import (
        VideoFileClip, AudioFileClip, CompositeVideoClip,
        CompositeAudioClip, concatenate_videoclips,
    )

    # Load voice audio to get duration
    voice_audio = AudioFileClip(audio_path)
    total_duration = voice_audio.duration

    # Build B-roll sequence to fill total_duration
    broll_clips = []
    accumulated = 0.0
    for path in broll_paths * 10:  # repeat to fill duration
        if accumulated >= total_duration:
            break
        try:
            clip = VideoFileClip(path).without_audio()
            clip = clip.resized(height=H) if clip.h < H else clip
            # Center-crop to 9:16
            if clip.w / clip.h > W / H:
                clip = clip.cropped(x_center=clip.w / 2, width=int(clip.h * W / H))
            else:
                clip = clip.resized(height=H)
                clip = clip.cropped(x_center=clip.w / 2, width=min(clip.w, W))
            clip = clip.resized((W, H))
            remaining = total_duration - accumulated
            if clip.duration > remaining:
                clip = clip.subclipped(0, remaining)
            broll_clips.append(clip)
            accumulated += clip.duration
        except Exception as e:
            logger.warning("Failed to load broll %s: %s", path, e)

    if not broll_clips:
        # Fallback: black background
        from moviepy import ColorClip
        broll_clips = [ColorClip((W, H), color=(10, 10, 10), duration=total_duration)]

    base_video = concatenate_videoclips(broll_clips).with_duration(total_duration)

    # Caption overlays
    caption_clips = build_caption_clips(word_timestamps, total_duration)

    layers = [base_video] + caption_clips
    composite = CompositeVideoClip(layers, size=(W, H))

    # Audio: voice + ducked music
    audio_tracks = [voice_audio]
    if music_path:
        try:
            music = AudioFileClip(music_path).with_duration(total_duration).subclipped(0, total_duration)
            duck_factor = 10 ** (music_duck_db / 20)
            music = music.with_volume_scaled(duck_factor)
            audio_tracks.append(music)
        except Exception as e:
            logger.warning("Music load failed: %s", e)

    final_audio = CompositeAudioClip(audio_tracks) if len(audio_tracks) > 1 else audio_tracks[0]
    composite = composite.with_audio(final_audio)

    composite.write_videofile(
        output_path,
        fps=fps,
        codec="libx264",
        audio_codec="aac",
        preset="medium",
        logger=None,
    )

    # Cleanup
    for c in broll_clips:
        try:
            c.close()
        except Exception:
            pass
    try:
        voice_audio.close()
        composite.close()
    except Exception:
        pass

    return output_path
