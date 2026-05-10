"""Video composition with moviepy 2.x for Devexana Reel Generator.

Layout:
  TOP: White card with hook text (instant, no animation)
  MIDDLE: Meme/image (Gemini AI generated) — fills the space
  BOTTOM: Logo + devexana.com CTA
"""

import logging
from typing import Optional

import numpy as np
from moviepy import ColorClip, CompositeVideoClip, ImageClip, VideoFileClip
import moviepy.video.fx as vfx

from config import BG_COLOR, VIDEO_HEIGHT, VIDEO_WIDTH
from images import (
    create_cta_image, create_fallback_meme_card,
    create_hook_card, create_overlay_hook, load_and_resize_image,
)
from transitions import fade_in, fade_out, ken_burns_zoom, slide_up

logger = logging.getLogger(__name__)


def _pil_to_clip(pil_img, duration: float, start: float = 0) -> ImageClip:
    """Convert a PIL RGBA image to a moviepy ImageClip."""
    arr = np.array(pil_img)
    clip = ImageClip(arr, transparent=True)
    clip = clip.with_duration(duration).with_start(start)
    return clip


def compose_reel(
    reel_data: dict,
    meme_image_bytes: Optional[bytes] = None,
    win_screenshot_bytes: Optional[bytes] = None,
    duration: float = 8,
    fps: int = 30,
    is_memegen: bool = False,
    show_cta: bool = True,
) -> CompositeVideoClip:
    """Compose any reel format.

    All formats now use the same layout:
    - White card at top (instant)
    - Gemini image fills the middle (fade in)
    - Logo + devexana.com CTA at bottom (fade in at end)
    """
    clips = []

    # Background
    bg = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=BG_COLOR)
    bg = bg.with_duration(duration)
    clips.append(bg)

    # Hook card — full width, top, NO animation
    hook_img = create_hook_card(reel_data["hook_text"], reel_data.get("sub_text"))
    hook_clip = _pil_to_clip(hook_img, duration=duration, start=0.0)
    hook_clip = hook_clip.with_position((0, 0))
    clips.append(hook_clip)

    # Meme area — fills below hook, down to CTA (or near bottom if no CTA)
    meme_area_top = hook_img.height
    if show_cta:
        cta_img = create_cta_image()
        cta_y = VIDEO_HEIGHT - 300
        meme_area_bottom = cta_y - 10
    else:
        cta_img = None
        cta_y = None
        meme_area_bottom = VIDEO_HEIGHT - 60

    meme_area_height = meme_area_bottom - meme_area_top

    if meme_image_bytes:
        meme_pil = load_and_resize_image(
            meme_image_bytes, max_width=VIDEO_WIDTH, max_height=meme_area_height,
            crop_watermark=is_memegen,
        )
    else:
        meme_pil = create_fallback_meme_card(
            reel_data.get("meme_top", ""), reel_data.get("meme_bottom", ""),
        )

    meme_x = (VIDEO_WIDTH - meme_pil.width) // 2
    meme_y = meme_area_top + (meme_area_height - meme_pil.height) // 2
    meme_clip = _pil_to_clip(meme_pil, duration=duration - 0.5, start=0.5)
    meme_clip = slide_up(meme_clip, final_pos=(meme_x, meme_y), duration=0.3, offset=100)
    meme_clip = ken_burns_zoom(meme_clip)
    clips.append(meme_clip)

    if show_cta and cta_img is not None:
        cta_start = min(1.0, duration * 0.12)
        cta_x = (VIDEO_WIDTH - cta_img.width) // 2
        cta_clip = _pil_to_clip(cta_img, duration=duration - cta_start, start=cta_start)
        cta_clip = cta_clip.with_position((cta_x, cta_y))
        cta_clip = fade_in(cta_clip, duration=0.4)
        clips.append(cta_clip)

    # Compose and fade out
    final = CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT))
    final = final.with_duration(duration)
    final = fade_out(final, duration=0.5)
    return final


def compose_video_reel(
    reel_data: dict,
    clip_path: str,
    duration: float = 8,
    fps: int = 30,
) -> CompositeVideoClip:
    """Compose a reel with real video clip as background + text overlay.

    The clip is already pre-processed by FFmpeg (1080x1920, looped, clean).
    We just overlay the hook text + CTA and keep the audio.
    """
    clips = []

    # Load the pre-processed clip (already 1080x1920, correct duration)
    video_clip = VideoFileClip(clip_path)
    if video_clip.duration > duration:
        video_clip = video_clip.subclipped(0, duration)
    video_clip = video_clip.with_duration(duration)
    clips.append(video_clip)

    # Semi-transparent dark overlay so text is readable
    overlay = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=(0, 0, 0))
    overlay = overlay.with_duration(duration).with_opacity(0.4)
    clips.append(overlay)

    # Hook text card at top — white card, instant
    hook_img = create_hook_card(reel_data["hook_text"], reel_data.get("sub_text"))
    hook_clip = _pil_to_clip(hook_img, duration=duration, start=0.0)
    hook_clip = hook_clip.with_position((0, 0))
    clips.append(hook_clip)

    # CTA at bottom
    cta_img = create_cta_image()
    cta_y = VIDEO_HEIGHT - 300
    cta_start = min(1.0, duration * 0.12)
    cta_x = (VIDEO_WIDTH - cta_img.width) // 2
    cta_clip = _pil_to_clip(cta_img, duration=duration - cta_start, start=cta_start)
    cta_clip = cta_clip.with_position((cta_x, cta_y))
    cta_clip = fade_in(cta_clip, duration=0.4)
    clips.append(cta_clip)

    # Compose — keep audio from the video clip
    final = CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT))
    final = final.with_duration(duration)
    final = fade_out(final, duration=0.5)
    return final


def compose_viral_reel(
    reel_data: dict,
    clip_path: str,
    duration: float = 8,
    fps: int = 30,
) -> CompositeVideoClip:
    """Compose a viral-style reel: black bg + hook at top + video in middle + CTA at bottom.

    Layout (no overlapping — each element has its own zone):
      TOP ZONE:    Black bg + hook text (~350px)
      MIDDLE ZONE: Video clip letterboxed to fit (~1280px)
      BOTTOM ZONE: Black bg + CTA bar (~290px)

    Audio kept from source clip.
    """
    clips = []

    # Determine actual duration from clip — no looping
    video_clip = VideoFileClip(clip_path)
    duration = min(duration, video_clip.duration)
    video_clip = video_clip.subclipped(0, duration)
    video_clip = video_clip.with_duration(duration)

    # Black background (full 1080x1920)
    bg = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=(0, 0, 0))
    bg = bg.with_duration(duration)
    clips.append(bg)

    # === Zone 1: Hook text at top ===
    hook_img = create_overlay_hook(reel_data["hook_text"])
    hook_y = 220  # Clear the Instagram Reels UI header (back arrow, camera icon)
    hook_clip = _pil_to_clip(hook_img, duration=duration, start=0.0)
    hook_clip = hook_clip.with_position((0, hook_y))
    clips.append(hook_clip)

    # Calculate zones — hook ends, then gap, then video, then gap, then CTA
    hook_bottom = hook_y + hook_img.height + 30  # 30px gap after hook

    # === Zone 3: CTA bar at bottom (calculate first to know video space) ===
    cta_img = create_cta_image()
    cta_gap_bottom = 100  # Gap from bottom edge
    cta_y = VIDEO_HEIGHT - cta_img.height - cta_gap_bottom
    cta_top = cta_y - 30  # 30px gap before CTA

    # === Zone 2: Video clip in the middle ===
    video_area_top = hook_bottom
    video_area_height = cta_top - video_area_top

    # Scale video to FILL width (1080px), then crop height to fit the zone
    # This avoids black side bars — video always spans full width
    clip_w, clip_h = video_clip.size
    scale = VIDEO_WIDTH / clip_w  # Always fill width
    new_w = VIDEO_WIDTH
    new_h = int(clip_h * scale)

    video_clip = video_clip.resized((new_w, new_h))

    # If the scaled video is taller than the zone, crop it centered
    if new_h > video_area_height:
        crop_y = (new_h - video_area_height) // 2
        video_clip = video_clip.cropped(
            x1=0, y1=crop_y, x2=new_w, y2=crop_y + video_area_height,
        )
        new_h = video_area_height

    # Center vertically in the middle zone
    video_x = 0
    video_y = video_area_top + (video_area_height - new_h) // 2
    video_clip = video_clip.with_position((video_x, video_y))
    clips.append(video_clip)

    # CTA — fades in early (adjust for short clips)
    cta_start = min(1.0, duration * 0.15)  # Show early to maximize brand exposure
    cta_x = (VIDEO_WIDTH - cta_img.width) // 2
    cta_clip = _pil_to_clip(cta_img, duration=duration - cta_start, start=cta_start)
    cta_clip = cta_clip.with_position((cta_x, cta_y))
    cta_clip = fade_in(cta_clip, duration=0.4)
    clips.append(cta_clip)

    # Compose — keep audio from video clip
    final = CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT))
    final = final.with_duration(duration)
    final = fade_out(final, duration=0.3)
    return final
