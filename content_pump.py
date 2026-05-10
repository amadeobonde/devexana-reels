#!/usr/bin/env python3
"""Content Pump — Quality-controlled batch content generator.

Generates diverse content across ALL formats, reviews each piece,
and sends only the good stuff to Telegram.

Usage:
    python content_pump.py
"""

import logging
import os
import random
import subprocess
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from captions import get_caption
from config import DEFAULT_FPS
from data import generate_reel_data, reset_batch_tracking
from memes import fetch_meme_image, generate_leaderboard_image, generate_meme_with_gemini
from clips import get_viral_clip
from telegram import send_message, send_reel, send_montage
from video import compose_reel, compose_video_reel, compose_viral_reel
from animated_formats import compose_imessage_reel, compose_reddit_reel, compose_notification_reel
from montage import generate_moody_reel
from madness_montage import generate_madness_montage
from scripts import generate_moody_script, generate_viral_script

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
GEMINI_KEY = (os.getenv("GEMINI_API_KEY") or "").strip() or None

OUTPUT_DIR = Path("./pump_output/")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# === QUALITY THRESHOLDS ===
MIN_FILE_SIZE_KB = 50          # Reject anything under 50KB (broken render)
MIN_MOODY_SIZE_KB = 500        # Montages should be at least 500KB
MIN_CAPTION_LENGTH = 30        # Captions need substance
MAX_CAPTION_LENGTH = 800       # Don't send novels


def quality_check(video_path: str, caption: str, fmt: str) -> tuple[bool, str]:
    """Review a piece of content. Returns (pass, reason)."""
    path = Path(video_path)

    # File exists?
    if not path.is_file():
        return False, "file doesn't exist"

    size_kb = path.stat().st_size / 1024

    # Size check
    min_size = MIN_MOODY_SIZE_KB if fmt in ("moody", "madness-montage") else MIN_FILE_SIZE_KB
    if size_kb < min_size:
        return False, f"too small ({size_kb:.0f}KB < {min_size}KB) — probably broken"

    # Caption check
    if not caption or len(caption.strip()) < MIN_CAPTION_LENGTH:
        return False, f"caption too short ({len(caption) if caption else 0} chars)"

    # Video duration check via ffprobe
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, timeout=10,
        )
        duration = float(result.stdout.strip()) if result.stdout.strip() else 0
        if duration < 3:
            return False, f"too short ({duration:.1f}s)"
        if duration > 60:
            return False, f"too long ({duration:.1f}s)"
    except Exception:
        pass  # If ffprobe fails, don't block

    return True, "passed"


def get_meme_for_reel(reel_data: dict) -> tuple:
    """Get meme image with Gemini/memegen fallback."""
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


def generate_standard_reel(fmt: str, idx: int) -> tuple[str, str, str]:
    """Generate a standard format reel. Returns (video_path, caption, format_name)."""
    video_path = str(OUTPUT_DIR / f"pump_{fmt}_{idx:03d}.mp4")
    caption = ""

    if fmt == "viral":
        # Viral format: Gemini generates hook + clip_search + caption in one call
        duration = random.choice([7, 8, 9, 10])
        script = generate_viral_script(GEMINI_KEY or "")
        reel_data = generate_reel_data("meme")  # Base data for fallback fields
        reel_data["hook_text"] = script["hook"]
        reel_data["format"] = "viral"
        reel_data["clip_search"] = script.get("clip_search", "")
        caption = script.get("caption", "")

        clip_path, clip_title = get_viral_clip(
            reel_data, target_duration=duration,
            search_override=reel_data.get("clip_search") or None,
            mute=False,
        )
        if clip_path:
            reel_data["clip_title"] = clip_title
            if not caption:
                caption = get_caption(GEMINI_KEY, reel_data)
            video = compose_viral_reel(reel_data, clip_path, duration, DEFAULT_FPS)
            try:
                os.unlink(clip_path)
            except OSError:
                pass
        else:
            # Fall back to standard video format
            fmt = "video"
            caption = get_caption(GEMINI_KEY, reel_data)
            clip_path, clip_title = get_viral_clip(reel_data, target_duration=duration)
            if clip_path:
                video = compose_video_reel(reel_data, clip_path, duration, DEFAULT_FPS)
                try:
                    os.unlink(clip_path)
                except OSError:
                    pass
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
        return video_path, caption, fmt

    reel_data = generate_reel_data("meme")
    duration = random.choice([6, 7, 8, 10, 12])

    if fmt == "video":
        clip_path, clip_title = get_viral_clip(reel_data, target_duration=duration)
        if clip_path:
            reel_data["clip_title"] = clip_title
            caption = get_caption(GEMINI_KEY, reel_data)
            video = compose_video_reel(reel_data, clip_path, duration, DEFAULT_FPS)
            try:
                os.unlink(clip_path)
            except OSError:
                pass
        else:
            # Fall back to meme
            fmt = "meme"
            meme_bytes, is_memegen = get_meme_for_reel(reel_data)
            caption = get_caption(GEMINI_KEY, reel_data)
            video = compose_reel(reel_data, meme_bytes, None, duration, DEFAULT_FPS, is_memegen=is_memegen)
    elif fmt == "notification":
        video = compose_notification_reel(reel_data, duration, DEFAULT_FPS)
        caption = get_caption(GEMINI_KEY, reel_data)
    elif fmt == "reddit":
        video = compose_reddit_reel(reel_data, duration, DEFAULT_FPS)
        caption = get_caption(GEMINI_KEY, reel_data)
    elif fmt == "imessage":
        video = compose_imessage_reel(reel_data, duration, DEFAULT_FPS)
        caption = get_caption(GEMINI_KEY, reel_data)
    elif fmt == "leaderboard":
        meme_bytes = None
        is_memegen = False
        if GEMINI_KEY:
            meme_bytes = generate_leaderboard_image(GEMINI_KEY, reel_data)
        if not meme_bytes:
            meme_bytes, is_memegen = get_meme_for_reel(reel_data)
        caption = get_caption(GEMINI_KEY, reel_data)
        video = compose_reel(reel_data, meme_bytes, None, duration, DEFAULT_FPS, is_memegen=is_memegen)
    else:  # meme
        meme_bytes, is_memegen = get_meme_for_reel(reel_data)
        caption = get_caption(GEMINI_KEY, reel_data)
        video = compose_reel(reel_data, meme_bytes, None, duration, DEFAULT_FPS, is_memegen=is_memegen)

    has_audio = video.audio is not None
    video.write_videofile(
        video_path, fps=DEFAULT_FPS, codec="libx264",
        audio=has_audio, audio_codec="aac" if has_audio else None,
        preset="medium", logger=None,
    )
    video.close()

    return video_path, caption, fmt


def generate_moody(idx: int) -> tuple[str, str]:
    """Generate a moody montage reel. Returns (video_path, caption)."""
    script = generate_moody_script(GEMINI_KEY or "")
    video_path = str(OUTPUT_DIR / f"pump_moody_{idx:03d}.mp4")

    result_path = generate_moody_reel(
        quote=script["quote"],
        pnl=script.get("pnl"),
        top_hook=script["hook"],
        duration=random.choice([18, 20, 22, 25]),
        output_path=video_path,
    )

    caption = script.get("caption", "")
    return result_path or "", caption


def generate_madness(idx: int) -> tuple[str, str]:
    """Generate a March Madness montage reel. Returns (video_path, caption)."""
    video_path = str(OUTPUT_DIR / f"pump_madness_{idx:03d}.mp4")

    result_path, caption = generate_madness_montage(
        api_key=GEMINI_KEY,
        duration=random.choice([18, 20, 22, 25]),
        output_path=video_path,
    )

    return result_path or "", caption


def send_to_telegram(video_path: str, caption: str, fmt: str, idx: int) -> bool:
    """Send content to Telegram with format label."""
    label = {
        "meme": "\U0001f3ad MEME REEL",
        "notification": "\U0001f4f1 NOTIFICATION REEL",
        "video": "\U0001f3ac VIDEO REEL",
        "reddit": "\U0001f4ac REDDIT REEL",
        "leaderboard": "\U0001f3c6 LEADERBOARD REEL",
        "imessage": "\U0001f4ac iMESSAGE REEL",
        "moody": "\U0001f5a4 MOODY MONTAGE",
        "viral": "\U0001f525 VIRAL REEL",
        "madness-montage": "\U0001f3c0 MARCH MADNESS MONTAGE",
    }.get(fmt, f"\U0001f4f9 {fmt.upper()} REEL")

    header = f"{label} #{idx}"

    # Send label first
    send_message(TOKEN, CHAT_ID, header)
    time.sleep(0.5)

    # Send content
    cap_path = Path(video_path).with_suffix(".txt")
    cap_path.write_text(caption, encoding="utf-8")
    if fmt in ("moody", "madness-montage"):
        # Montages: send as document (fullscreen, no letterbox) + as video (easy to forward/save)
        ok = send_montage(TOKEN, CHAT_ID, video_path, str(cap_path))
        if ok:
            time.sleep(1)
            send_reel(TOKEN, CHAT_ID, video_path, str(cap_path))
    else:
        ok = send_reel(TOKEN, CHAT_ID, video_path, str(cap_path))
    return ok


def main():
    if not TOKEN or not CHAT_ID:
        print("ERROR: Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env")
        sys.exit(1)

    print("=" * 50)
    print("  DEVEXANA CONTENT PUMP")
    print("  Quality Control Agent Active")
    print("=" * 50)

    # === CONTENT PLAN ===
    # Standard formats (no audio needed — user adds trending audio on IG)
    standard_formats = [
        "meme", "meme",                        # 2 meme reels
        "notification", "notification",         # 2 notification reels
        "reddit",                               # 1 reddit reel
        "imessage",                             # 1 imessage reel
        "leaderboard",                          # 1 leaderboard reel
        "video", "video",                       # 2 video reels (clip + white card)
        "viral", "viral", "viral", "viral", "viral",  # 5 viral reels (highest priority)
    ]
    random.shuffle(standard_formats)

    # Moody montages (audio baked in — these are the premium content)
    moody_count = 3
    madness_count = 2  # March Madness highlight montages

    total = len(standard_formats) + moody_count + madness_count
    sent = 0
    rejected = 0
    errors = 0

    send_message(TOKEN, CHAT_ID,
        f"\U0001f916 Content Pump starting!\n\n"
        f"Generating {len(standard_formats)} standard reels + {moody_count} moody + {madness_count} March Madness montages.\n"
        f"Quality control is ON \u2014 only the good stuff gets through.\n\n"
        f"Go to sleep, wake up to content \U0001f525"
    )

    reset_batch_tracking()

    # === PHASE 0: MARCH MADNESS MONTAGES (seasonal premium) ===
    print(f"\n{'='*40}")
    print(f"  PHASE 0: MARCH MADNESS MONTAGES ({madness_count})")
    print(f"{'='*40}\n")

    for i in range(1, madness_count + 1):
        print(f"\n[MADNESS {i}/{madness_count}] Generating March Madness montage...")
        try:
            video_path, caption = generate_madness(i)
            if not video_path:
                print(f"  \u2717 Generation failed")
                errors += 1
                continue

            passed, reason = quality_check(video_path, caption, "madness-montage")
            if passed:
                print(f"  \u2713 QC PASSED \u2014 sending to Telegram")
                ok = send_to_telegram(video_path, caption, "madness-montage", i)
                if ok:
                    sent += 1
                    print(f"  \u2713 SENT")
                else:
                    print(f"  \u2717 Telegram send failed")
                    errors += 1
            else:
                print(f"  \u2717 QC REJECTED: {reason}")
                rejected += 1
        except Exception as e:
            print(f"  \u2717 ERROR: {e}")
            errors += 1

        time.sleep(2)

    # === PHASE 1: MOODY MONTAGES (premium, do first) ===
    print(f"\n{'='*40}")
    print(f"  PHASE 1: MOODY MONTAGES ({moody_count})")
    print(f"{'='*40}\n")

    for i in range(1, moody_count + 1):
        print(f"\n[MOODY {i}/{moody_count}] Generating montage...")
        try:
            video_path, caption = generate_moody(i)
            if not video_path:
                print(f"  ✗ Generation failed")
                errors += 1
                continue

            passed, reason = quality_check(video_path, caption, "moody")
            if passed:
                print(f"  ✓ QC PASSED — sending to Telegram")
                ok = send_to_telegram(video_path, caption, "moody", i)
                if ok:
                    sent += 1
                    print(f"  ✓ SENT")
                else:
                    print(f"  ✗ Telegram send failed")
                    errors += 1
            else:
                print(f"  ✗ QC REJECTED: {reason}")
                rejected += 1
        except Exception as e:
            print(f"  ✗ ERROR: {e}")
            errors += 1

        # Brief pause between montages
        time.sleep(2)

    # === PHASE 2: STANDARD REELS ===
    print(f"\n{'='*40}")
    print(f"  PHASE 2: STANDARD REELS ({len(standard_formats)})")
    print(f"{'='*40}\n")

    for i, fmt in enumerate(standard_formats, 1):
        print(f"\n[{fmt.upper()} {i}/{len(standard_formats)}] Generating...")
        try:
            video_path, caption, actual_fmt = generate_standard_reel(fmt, i)

            passed, reason = quality_check(video_path, caption, actual_fmt)
            if passed:
                print(f"  ✓ QC PASSED — sending to Telegram")
                ok = send_to_telegram(video_path, caption, actual_fmt, sent + 1)
                if ok:
                    sent += 1
                    print(f"  ✓ SENT (#{sent})")
                else:
                    print(f"  ✗ Telegram send failed")
                    errors += 1
            else:
                print(f"  ✗ QC REJECTED: {reason}")
                rejected += 1
        except Exception as e:
            print(f"  ✗ ERROR: {e}")
            errors += 1

        # Brief pause to not hammer APIs
        time.sleep(1)

    # === FINAL REPORT ===
    print(f"\n{'='*50}")
    print(f"  CONTENT PUMP COMPLETE")
    print(f"{'='*50}")
    print(f"  Sent:     {sent}/{total}")
    print(f"  Rejected: {rejected} (quality control)")
    print(f"  Errors:   {errors}")
    print(f"{'='*50}\n")

    send_message(TOKEN, CHAT_ID,
        f"✅ Content Pump done!\n\n"
        f"📬 Sent: {sent} reels\n"
        f"🚫 Rejected: {rejected} (didn't pass QC)\n"
        f"❌ Errors: {errors}\n\n"
        f"Wake up and post! 🔥"
    )


if __name__ == "__main__":
    main()
