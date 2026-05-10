from __future__ import annotations
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

FORMATS = {
    "reels": (1080, 1920),    # 9:16
    "feed": (1080, 1080),     # 1:1
    "youtube": (1920, 1080),  # 16:9
}


def export_formats(source_path: str, output_dir: str, job_id: str) -> dict[str, str]:
    """Export source 9:16 video into 3 formats. Returns {format_name: path}."""
    from moviepy import VideoFileClip, ColorClip, CompositeVideoClip

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = {}

    try:
        clip = VideoFileClip(source_path)
    except Exception as e:
        logger.error("Cannot open source video %s: %s", source_path, e)
        return paths

    for fmt, (w, h) in FORMATS.items():
        dest = str(out / f"{job_id}_{fmt}.mp4")
        try:
            # Scale and crop/pad to target dimensions
            src_ratio = clip.w / clip.h
            tgt_ratio = w / h
            if abs(src_ratio - tgt_ratio) < 0.01:
                resized = clip.resized((w, h))
            elif src_ratio > tgt_ratio:
                # Wider than target — crop sides
                resized = clip.resized(height=h).cropped(x_center=clip.resized(height=h).w / 2, width=w)
            else:
                # Taller than target — fit to height, pad sides with black bars
                fitted = clip.resized(height=h)
                bg = ColorClip((w, h), color=(0, 0, 0), duration=clip.duration)
                x_off = (w - fitted.w) // 2
                fitted = fitted.with_position((x_off, 0))
                resized = CompositeVideoClip([bg, fitted], size=(w, h)).with_audio(clip.audio)

            resized.write_videofile(dest, codec="libx264", audio_codec="aac", preset="medium", logger=None)
            resized.close()
            paths[fmt] = dest
            logger.info("Exported %s -> %s", fmt, dest)
        except Exception as e:
            logger.warning("Export %s failed: %s", fmt, e)

    clip.close()
    return paths


def extract_thumbnail(video_path: str, output_path: str, at_second: float = 1.0) -> Optional[str]:
    """Extract best frame as JPEG thumbnail."""
    try:
        from moviepy import VideoFileClip
        clip = VideoFileClip(video_path)
        t = min(at_second, clip.duration * 0.3)
        frame = clip.get_frame(t)
        clip.close()

        from PIL import Image
        import numpy as np
        img = Image.fromarray(frame.astype(np.uint8))
        img.save(output_path, "JPEG", quality=90)
        return output_path
    except Exception as e:
        logger.warning("Thumbnail extraction failed: %s", e)
        return None
