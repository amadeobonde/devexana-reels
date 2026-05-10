#!/usr/bin/env python3
"""Batch generator — creates content WITHOUT sending.

Generates reels into ./review_queue/ for manual/agent review.
Each reel gets: video.mp4, caption.txt, and 3 preview frames (start, mid, end).

Usage:
    python generate_batch.py --type moody --count 3
    python generate_batch.py --type standard --count 15
    python generate_batch.py --type all
"""

import argparse
import logging
import os
import random
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from captions import get_caption
from config import DEFAULT_FPS
from data import generate_reel_data, reset_batch_tracking
from memes import fetch_meme_image, generate_leaderboard_image, generate_meme_with_gemini
from clips import get_viral_clip
from video import compose_reel, compose_video_reel, compose_viral_reel
from animated_formats import compose_imessage_reel, compose_reddit_reel, compose_notification_reel
from montage import generate_moody_reel
from scripts import generate_moody_script, generate_viral_script

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

GEMINI_KEY = (os.getenv("GEMINI_API_KEY") or "").strip() or None
QUEUE_DIR = Path("./review_queue/")


def extract_preview_frames(video_path: str, output_dir: str) -> list[str]:
    """Extract 3 frames from a video: start (1s), middle, end (-1s). Returns frame paths."""
    frames = []
    # Get duration
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", video_path],
            capture_output=True, text=True, timeout=10,
        )
        duration = float(result.stdout.strip()) if result.stdout.strip() else 8.0
    except Exception:
        duration = 8.0

    timestamps = [1.0, duration / 2, max(duration - 1.5, 2.0)]
    for i, ts in enumerate(timestamps):
        frame_path = os.path.join(output_dir, f"frame_{i+1}.png")
        cmd = [
            "ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", video_path,
            "-frames:v", "1", "-q:v", "2", frame_path,
        ]
        subprocess.run(cmd, capture_output=True, timeout=15)
        if os.path.exists(frame_path):
            frames.append(frame_path)
    return frames


def get_meme_for_reel(reel_data: dict) -> tuple:
    use_memegen = random.random() < 0.3
    if use_memegen:
        template = reel_data.get("meme_template", "stonks")
        top = reel_data.get("meme_top", "")
        bottom = reel_data.get("meme_bottom", "")
        result = fetch_meme_image(template, top, bottom)
        if result:
            return result, True
    if GEMINI_KEY:
        result = generate_meme_with_gemini(GEMINI_KEY, reel_data)
        if result:
            return result, False
    template = reel_data.get("meme_template", "stonks")
    top = reel_data.get("meme_top", "")
    bottom = reel_data.get("meme_bottom", "")
    return fetch_meme_image(template, top, bottom), True


def generate_one_standard(fmt: str, reel_dir: Path) -> dict:
    """Generate one standard reel. Returns metadata dict."""
    video_path = str(reel_dir / "video.mp4")

    if fmt == "viral":
        duration = random.choice([7, 8, 9, 10])
        script = generate_viral_script(GEMINI_KEY or "")
        reel_data = generate_reel_data("meme")
        reel_data["hook_text"] = script["hook"]
        reel_data["format"] = "viral"
        reel_data["clip_search"] = script.get("clip_search", "")

        clip_path, clip_title = get_viral_clip(
            reel_data, target_duration=duration,
            search_override=reel_data.get("clip_search") or None,
            mute=False,
        )
        if clip_path:
            reel_data["clip_title"] = clip_title
            video = compose_viral_reel(reel_data, clip_path, duration, DEFAULT_FPS)
            try:
                os.unlink(clip_path)
            except OSError:
                pass
        else:
            fmt = "meme"
            meme_bytes, is_memegen = get_meme_for_reel(reel_data)
            video = compose_reel(reel_data, meme_bytes, None, duration, DEFAULT_FPS, is_memegen=is_memegen)

        has_audio = video.audio is not None
        video.write_videofile(
            video_path, fps=DEFAULT_FPS, codec="libx264",
            audio=has_audio, audio_codec="aac" if has_audio else None,
            preset="medium", logger=None,
        )
        video.close()

        caption = script.get("caption", "") or get_caption(GEMINI_KEY, reel_data)
        (reel_dir / "caption.txt").write_text(caption, encoding="utf-8")
        frames = extract_preview_frames(video_path, str(reel_dir))

        return {
            "format": fmt,
            "video_path": video_path,
            "caption": caption,
            "frames": frames,
            "hook": reel_data.get("hook_text", ""),
            "bot_name": reel_data.get("bot_name", ""),
            "duration": duration,
        }

    reel_data = generate_reel_data("meme")
    duration = random.choice([6, 7, 8, 10, 12])

    if fmt == "video":
        clip_path, clip_title = get_viral_clip(reel_data, target_duration=duration)
        if clip_path:
            reel_data["clip_title"] = clip_title
            video = compose_video_reel(reel_data, clip_path, duration, DEFAULT_FPS)
            try: os.unlink(clip_path)
            except OSError: pass
        else:
            fmt = "meme"
            meme_bytes, is_memegen = get_meme_for_reel(reel_data)
            video = compose_reel(reel_data, meme_bytes, None, duration, DEFAULT_FPS, is_memegen=is_memegen)
    elif fmt == "notification":
        video = compose_notification_reel(reel_data, duration, DEFAULT_FPS)
    elif fmt == "reddit":
        video = compose_reddit_reel(reel_data, duration, DEFAULT_FPS)
    elif fmt == "imessage":
        video = compose_imessage_reel(reel_data, duration, DEFAULT_FPS)
    elif fmt == "leaderboard":
        meme_bytes = None
        is_memegen = False
        if GEMINI_KEY:
            meme_bytes = generate_leaderboard_image(GEMINI_KEY, reel_data)
        if not meme_bytes:
            meme_bytes, is_memegen = get_meme_for_reel(reel_data)
        video = compose_reel(reel_data, meme_bytes, None, duration, DEFAULT_FPS, is_memegen=is_memegen)
    else:
        meme_bytes, is_memegen = get_meme_for_reel(reel_data)
        video = compose_reel(reel_data, meme_bytes, None, duration, DEFAULT_FPS, is_memegen=is_memegen)

    has_audio = video.audio is not None
    video.write_videofile(
        video_path, fps=DEFAULT_FPS, codec="libx264",
        audio=has_audio, audio_codec="aac" if has_audio else None,
        preset="medium", logger=None,
    )
    video.close()

    caption = get_caption(GEMINI_KEY, reel_data)
    (reel_dir / "caption.txt").write_text(caption, encoding="utf-8")

    # Extract preview frames
    frames = extract_preview_frames(video_path, str(reel_dir))

    return {
        "format": fmt,
        "video_path": video_path,
        "caption": caption,
        "frames": frames,
        "hook": reel_data.get("hook_text", ""),
        "bot_name": reel_data.get("bot_name", ""),
        "duration": duration,
    }


def generate_one_moody(reel_dir: Path) -> dict:
    """Generate one moody montage. Returns metadata dict."""
    script = generate_moody_script(GEMINI_KEY or "")
    video_path = str(reel_dir / "video.mp4")

    result_path = generate_moody_reel(
        quote=script["quote"],
        pnl=script.get("pnl"),
        top_hook=script["hook"],
        duration=random.choice([18, 20, 22, 25]),
        output_path=video_path,
    )

    caption = script.get("caption", "")
    (reel_dir / "caption.txt").write_text(caption, encoding="utf-8")

    frames = []
    if result_path:
        frames = extract_preview_frames(video_path, str(reel_dir))

    return {
        "format": "moody",
        "video_path": result_path or "",
        "caption": caption,
        "frames": frames,
        "hook": script.get("hook", ""),
        "quote": script.get("quote", ""),
        "pnl": script.get("pnl", 0),
    }


def main():
    parser = argparse.ArgumentParser(description="Batch generate content for review")
    parser.add_argument("--type", choices=["moody", "standard", "all"], default="all")
    parser.add_argument("--moody-count", type=int, default=3)
    parser.add_argument("--standard-count", type=int, default=15)
    args = parser.parse_args()

    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    reset_batch_tracking()

    generated = []

    if args.type in ("moody", "all"):
        print(f"\n=== GENERATING {args.moody_count} MOODY MONTAGES ===\n")
        for i in range(1, args.moody_count + 1):
            reel_dir = QUEUE_DIR / f"moody_{i:03d}"
            reel_dir.mkdir(parents=True, exist_ok=True)
            print(f"[MOODY {i}/{args.moody_count}] Generating...")
            try:
                meta = generate_one_moody(reel_dir)
                meta["reel_dir"] = str(reel_dir)
                meta["index"] = i
                generated.append(meta)
                if meta["video_path"]:
                    size_mb = os.path.getsize(meta["video_path"]) / (1024*1024)
                    print(f"  ✓ Generated ({size_mb:.1f}MB, {len(meta['frames'])} frames)")
                else:
                    print(f"  ✗ Failed")
            except Exception as e:
                print(f"  ✗ Error: {e}")

    if args.type in ("standard", "all"):
        formats = [
            "meme", "meme",
            "notification", "notification",
            "reddit",
            "imessage",
            "leaderboard",
            "video", "video",
            "viral", "viral", "viral", "viral", "viral",
        ]
        if args.standard_count < len(formats):
            formats = formats[:args.standard_count]
        random.shuffle(formats)

        print(f"\n=== GENERATING {len(formats)} STANDARD REELS ===\n")
        for i, fmt in enumerate(formats, 1):
            reel_dir = QUEUE_DIR / f"{fmt}_{i:03d}"
            reel_dir.mkdir(parents=True, exist_ok=True)
            print(f"[{fmt.upper()} {i}/{len(formats)}] Generating...")
            try:
                meta = generate_one_standard(fmt, reel_dir)
                meta["reel_dir"] = str(reel_dir)
                meta["index"] = i
                generated.append(meta)
                size_kb = os.path.getsize(meta["video_path"]) / 1024
                print(f"  ✓ Generated ({size_kb:.0f}KB, {len(meta['frames'])} frames)")
            except Exception as e:
                print(f"  ✗ Error: {e}")

    # Write manifest for review agent
    manifest_path = QUEUE_DIR / "manifest.txt"
    with open(manifest_path, "w") as f:
        for meta in generated:
            f.write(f"{meta.get('reel_dir', '')}|{meta['format']}|{meta.get('video_path', '')}|{len(meta.get('frames', []))}\n")

    print(f"\n=== DONE: {len(generated)} reels in {QUEUE_DIR}/ ===")
    print(f"Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
