#!/usr/bin/env python3
"""Devexana Reel Generator — CLI entry point.

Generates silent Instagram Reels (9:16 vertical video) with AI-generated captions
for the Devexana brand.

Usage:
    python generate.py --count 9 --output ./reels/
    python generate.py --count 1 --gemini-key YOUR_KEY --output ./test/
"""

import argparse
import logging
import os
import random
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from captions import get_caption
from config import DEFAULT_DURATION, DEFAULT_FPS
from data import generate_reel_data, reset_batch_tracking
from memes import fetch_blank_meme, fetch_meme_image, generate_leaderboard_image, generate_meme_with_gemini
from screenshots import generate_win_screenshot
from clips import get_viral_clip
from telegram import send_message, send_reel
from video import compose_reel, compose_video_reel, compose_viral_reel
from animated_formats import compose_imessage_reel, compose_reddit_reel, compose_notification_reel
from render import render_reel
from montage import generate_moody_reel
from scripts import generate_moody_script, generate_viral_script
from madness_content import generate_madness_content
from madness_montage import generate_madness_montage

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Devexana Reel Generator — silent Instagram Reels with AI captions",
    )
    parser.add_argument("--count", type=int, default=9, help="Number of reels to generate (default: 9)")
    parser.add_argument(
        "--format",
        choices=["meme", "market", "leaderboard", "mix", "moody", "madness", "madness-montage", "viral"],
        default="mix",
        help="Reel format (default: mix). 'moody' = cinematic montage. 'viral' = full-frame clip + overlay hook. 'madness' = March Madness screenshots. 'madness-montage' = March Madness beat-synced highlights",
    )
    parser.add_argument(
        "--gemini-key", type=str,
        default=(os.getenv("GEMINI_API_KEY") or "").strip() or None,
        help="Google Gemini API key (or set GEMINI_API_KEY in .env)",
    )
    parser.add_argument("--meme", type=str, default=None, help="Path to a specific image to use")
    parser.add_argument("--image-dir", type=str, default=None, help="Folder of images to randomly pick from")
    parser.add_argument("--output", type=str, default="./output/", help="Output directory (default: ./output/)")
    parser.add_argument(
        "--renderer",
        choices=["moviepy", "remotion"],
        default="moviepy",
        help="Rendering backend (default: moviepy)",
    )
    parser.add_argument("--duration", type=float, default=DEFAULT_DURATION, help="Reel duration in seconds (default: 8)")
    parser.add_argument("--fps", type=int, default=DEFAULT_FPS, help="Frames per second (default: 30)")
    parser.add_argument("--no-meme-text", action="store_true", help="Fetch blank meme templates (no text)")
    parser.add_argument(
        "--telegram-token", type=str,
        default=os.getenv("TELEGRAM_BOT_TOKEN"),
        help="Telegram bot token (or set TELEGRAM_BOT_TOKEN in .env)",
    )
    parser.add_argument(
        "--telegram-chat-id", type=str,
        default=os.getenv("TELEGRAM_CHAT_ID"),
        help="Telegram chat ID (or set TELEGRAM_CHAT_ID in .env)",
    )
    return parser.parse_args()


def get_image_from_dir(image_dir: str) -> bytes | None:
    """Load a random image from a directory."""
    supported = {".png", ".jpg", ".jpeg", ".webp"}
    path = Path(image_dir)
    if not path.is_dir():
        logger.warning("Image directory not found: %s", image_dir)
        return None

    files = [f for f in path.iterdir() if f.suffix.lower() in supported]
    if not files:
        logger.warning("No supported images found in: %s", image_dir)
        return None

    chosen = random.choice(files)
    return chosen.read_bytes()


def get_image_from_path(image_path: str) -> bytes | None:
    """Load an image from a specific path."""
    path = Path(image_path)
    if not path.is_file():
        logger.warning("Image file not found: %s", image_path)
        return None
    return path.read_bytes()


def get_meme_image(reel_data: dict, args: argparse.Namespace) -> tuple[bytes | None, bool]:
    """Get the meme image for a reel. Returns (image_bytes, is_memegen).

    ~70% Gemini AI memes, ~30% memegen.link for organic variety.
    """
    use_memegen = random.random() < 0.3

    if use_memegen and not args.meme and not args.image_dir:
        template = reel_data.get("meme_template", "stonks")
        top = reel_data.get("meme_top", "")
        bottom = reel_data.get("meme_bottom", "")
        result = fetch_meme_image(template, top, bottom)
        if result:
            logger.info("Using memegen.link for organic variety")
            return result, True

    # Gemini AI meme
    if args.gemini_key:
        result = generate_meme_with_gemini(args.gemini_key, reel_data)
        if result:
            return result, False
        logger.info("  Gemini meme failed, trying fallbacks...")

    if args.meme:
        result = get_image_from_path(args.meme)
        if result:
            return result, False
    if args.image_dir:
        result = get_image_from_dir(args.image_dir)
        if result:
            return result, False

    # Final fallback: memegen.link
    template = reel_data.get("meme_template", "stonks")
    if args.no_meme_text:
        return fetch_blank_meme(template), True
    top = reel_data.get("meme_top", "")
    bottom = reel_data.get("meme_bottom", "")
    return fetch_meme_image(template, top, bottom), True


def determine_caption_source(args: argparse.Namespace) -> str:
    """Return a human-readable label for the caption source."""
    return "Gemini" if args.gemini_key else "fallback bank"


def determine_image_source(args: argparse.Namespace) -> str:
    """Return a human-readable label for the image source."""
    if args.gemini_key:
        return "Gemini AI"
    if args.meme:
        return "custom image"
    if args.image_dir:
        return "image directory"
    return "memegen.link"


def main() -> None:
    """Main entry point."""
    args = parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    image_source = determine_image_source(args)
    caption_source = determine_caption_source(args)

    reset_batch_tracking()

    use_remotion = args.renderer == "remotion"

    print("\U0001f916 Devexana Reel Generator")
    print("\u2501" * 25)
    print(f"Format: {args.format} | Count: {args.count} | Image: {image_source} | Captions: {caption_source} | Renderer: {args.renderer}")
    print()

    # Duration variation — different lengths keep content fresh
    duration_options = [6, 7, 8, 10, 12]

    # 6 format types — maximum variety, no two posts the same
    # Removed "video" (worse version of viral) and "notification" (looks fake).
    # Kept high-performers: viral, meme, reddit, leaderboard, imessage, appdemo
    format_cycle = ["viral", "meme", "viral", "reddit", "viral", "leaderboard", "imessage", "viral", "appdemo", "viral", "meme"]

    for i in range(1, args.count + 1):
        # === MOODY FORMAT — separate pipeline ===
        if args.format == "moody":
            video_filename = f"devexana_moody_{i:03d}.mp4"
            caption_filename = f"devexana_moody_{i:03d}.txt"
            video_path = output_dir / video_filename
            caption_path = output_dir / caption_filename

            # Generate script via Gemini (or fallback)
            script = generate_moody_script(args.gemini_key) if args.gemini_key else generate_moody_script("")
            print(f'[{i}/{args.count}] format=moody | hook="{script["hook"]}" | quote="{script["quote"][:40]}..."')

            print("  → Generating moody montage...", end=" ", flush=True)
            result_path = generate_moody_reel(
                quote=script["quote"],
                pnl=script.get("pnl"),
                top_hook=script["hook"],
                duration=random.choice([18, 20, 22, 25]),
                output_path=str(video_path),
            )
            if result_path:
                print("✓")
            else:
                print("✗ (check audio/clip library)")
                continue

            # Save caption
            caption_path.write_text(script.get("caption", ""), encoding="utf-8")
            print(f"  → Saved: {video_path} + .txt")

            # Send via sendDocument (preserves 9:16, no letterboxing)
            if args.telegram_token and args.telegram_chat_id:
                from telegram import send_montage
                print("  → Sending to Telegram (sendDocument)...", end=" ", flush=True)
                ok = send_montage(args.telegram_token, args.telegram_chat_id, str(video_path), str(caption_path))
                print("✓" if ok else "✗ (send failed)")
            print()
            continue

        # === MADNESS FORMAT — March Madness Kalshi screenshot reels ===
        if args.format == "madness":
            video_filename = f"devexana_madness_{i:03d}.mp4"
            caption_filename = f"devexana_madness_{i:03d}.txt"
            video_path = output_dir / video_filename
            caption_path = output_dir / caption_filename

            content = generate_madness_content(args.gemini_key or "")
            game = content.get("game", {})
            game_label = f"{game.get('winner', '?')} {game.get('score', '')}"
            print(f'[{i}/{args.count}] format=madness | game="{game_label}" | hook="{content["hook_text"][:40]}..."')

            # Generate Kalshi win screenshot via Gemini image editing
            print("  → Generating Kalshi win screenshot...", end=" ", flush=True)
            screenshot_bytes = None
            if args.gemini_key:
                screenshot_bytes = generate_win_screenshot(args.gemini_key, {
                    "market_name": content["market_name"],
                    "pick": content["pick"],
                    "cost": content["cost"],
                    "payout": content["payout"],
                    "date": content["date"],
                })

            if screenshot_bytes:
                print("✓")
            else:
                print("✗ (using reference image)")
                # Fallback: use the raw reference screenshot
                ref_path = Path(__file__).parent / "kalshi_win_screenshot.png"
                if ref_path.is_file():
                    screenshot_bytes = ref_path.read_bytes()

            if not screenshot_bytes:
                print("  ✗ (no screenshot available, skipping)")
                continue

            # Build reel with screenshot as the main image
            reel_data = generate_reel_data("meme")
            reel_data["hook_text"] = content["hook_text"]
            reel_data["sub_text"] = None
            reel_duration = random.choice([6, 7, 8, 10])

            print(f"  → Rendering ({reel_duration}s)...", end=" ", flush=True)
            video = compose_reel(reel_data, screenshot_bytes, None, reel_duration, args.fps)
            has_audio = video.audio is not None
            video.write_videofile(
                str(video_path),
                fps=args.fps,
                codec="libx264",
                audio=has_audio,
                audio_codec="aac" if has_audio else None,
                preset="medium",
                logger=None,
            )
            video.close()
            print("✓")

            # Save caption
            caption_path.write_text(content.get("caption", ""), encoding="utf-8")
            print(f"  → Saved: {video_path} + .txt")

            # Send to Telegram
            if args.telegram_token and args.telegram_chat_id:
                print("  → Sending to Telegram...", end=" ", flush=True)
                ok = send_reel(args.telegram_token, args.telegram_chat_id, str(video_path), str(caption_path))
                print("✓" if ok else "✗ (send failed)")
            print()
            continue

        # === MADNESS-MONTAGE FORMAT — beat-synced March Madness highlights ===
        if args.format == "madness-montage":
            video_filename = f"devexana_madness_montage_{i:03d}.mp4"
            caption_filename = f"devexana_madness_montage_{i:03d}.txt"
            video_path = output_dir / video_filename
            caption_path = output_dir / caption_filename

            print(f'[{i}/{args.count}] format=madness-montage')
            print("  → Generating March Madness montage...", end=" ", flush=True)

            result_path, caption = generate_madness_montage(
                api_key=args.gemini_key,
                duration=random.choice([18, 20, 22, 25]),
                output_path=str(video_path),
            )

            if result_path:
                print("✓")
            else:
                print("✗ (check audio/clip library)")
                continue

            caption_path.write_text(caption, encoding="utf-8")
            print(f"  → Saved: {video_path} + .txt")

            # Send via sendDocument (no black bars)
            if args.telegram_token and args.telegram_chat_id:
                from telegram import send_montage
                print("  → Sending to Telegram (sendDocument)...", end=" ", flush=True)
                ok = send_montage(args.telegram_token, args.telegram_chat_id, str(video_path), str(caption_path))
                print("✓" if ok else "✗ (send failed)")
            print()
            continue

        if args.format == "mix":
            forced_fmt = format_cycle[(i - 1) % len(format_cycle)]
            reel_data = generate_reel_data("meme")
        elif args.format == "viral":
            forced_fmt = "viral"
            reel_data = generate_reel_data("meme")
        else:
            reel_data = generate_reel_data(args.format)
            forced_fmt = reel_data["format"]
        fmt = forced_fmt
        reel_duration = random.choice(duration_options) if args.duration == DEFAULT_DURATION else args.duration

        # === VIRAL FORMAT — Gemini script + full-frame clip + overlay ===
        if fmt == "viral":
            reel_duration = random.choice([7, 8, 9, 10])
            script = generate_viral_script(args.gemini_key or "")
            reel_data["hook_text"] = script["hook"]
            reel_data["format"] = "viral"
            reel_data["clip_search"] = script.get("clip_search", "")
            viral_caption = script.get("caption", "")

            hook_preview = reel_data["hook_text"].replace("\n", " ")[:50]
            print(f'[{i}/{args.count}] format=viral | hook="{hook_preview}..."')

            video_filename = f"devexana_reel_{i:03d}.mp4"
            caption_filename = f"devexana_reel_{i:03d}.txt"
            video_path = output_dir / video_filename
            caption_path = output_dir / caption_filename

            print("  → Sourcing viral clip...", end=" ", flush=True)
            clip_path, clip_title = get_viral_clip(
                reel_data, target_duration=reel_duration,
                search_override=reel_data.get("clip_search") or None,
                mute=False,
            )
            if clip_path:
                print(f"✓ ({clip_title})")
                video = compose_viral_reel(reel_data, clip_path, reel_duration, args.fps)
                try:
                    os.unlink(clip_path)
                except OSError:
                    pass
            else:
                print("✗ (falling back to meme)")
                meme_bytes, is_memegen = get_meme_image(reel_data, args)
                video = compose_reel(reel_data, meme_bytes, None, reel_duration, args.fps, is_memegen=is_memegen)

            print(f"  → Rendering ({reel_duration}s)...", end=" ", flush=True)
            has_audio = video.audio is not None
            video.write_videofile(
                str(video_path), fps=args.fps, codec="libx264",
                audio=has_audio, audio_codec="aac" if has_audio else None,
                preset="medium", logger=None,
            )
            video.close()
            print("✓")

            caption = viral_caption or get_caption(args.gemini_key, reel_data)
            caption_path.write_text(caption, encoding="utf-8")

            size_kb = video_path.stat().st_size / 1024
            print(f"  → Saved: {video_filename} ({size_kb:.0f}KB)")
            print(f"  → Caption: {caption_filename}")
            if args.telegram_token and args.telegram_chat_id:
                send_reel(args.telegram_token, args.telegram_chat_id, str(video_path), str(caption_path))
            continue

        hook_preview = reel_data["hook_text"].replace("\n", " ")[:50]

        print(f'[{i}/{args.count}] format={fmt} | hook="{hook_preview}..." | bot={reel_data["bot_name"]}')

        # Export paths
        video_filename = f"devexana_reel_{i:03d}.mp4"
        caption_filename = f"devexana_reel_{i:03d}.txt"
        video_path = output_dir / video_filename
        caption_path = output_dir / caption_filename

        # === VIDEO FORMAT — viral clip + text overlay ===
        clip_path = None
        meme_bytes = None
        is_memegen = False

        if fmt == "video":
            print("  \u2192 Sourcing viral clip...", end=" ", flush=True)
            clip_path, clip_title = get_viral_clip(reel_data, target_duration=reel_duration)
            if clip_path:
                print(f"\u2713 ({clip_title})")
                reel_data["clip_title"] = clip_title
            else:
                print("\u2717 (falling back to meme)")
                fmt = "meme"

        # Get meme image for image-based formats
        if fmt in ("meme", "appdemo"):
            print("  \u2192 Generating meme...", end=" ", flush=True)
            meme_bytes, is_memegen = get_meme_image(reel_data, args)
            print("\u2713" if meme_bytes else "\u2717 (using fallback)")
        elif fmt == "leaderboard":
            print("  \u2192 Generating leaderboard...", end=" ", flush=True)
            if args.gemini_key:
                meme_bytes = generate_leaderboard_image(args.gemini_key, reel_data)
            # Don't fall back to memegen for leaderboard — use None and let
            # compose_reel render the PIL-based leaderboard cards instead
            print("\u2713" if meme_bytes else "(using built-in leaderboard)")

        # Caption
        print(f"  \u2192 Generating caption ({caption_source})...", end=" ", flush=True)
        caption = get_caption(args.gemini_key, reel_data)
        print("\u2713")

        # === RENDER ===
        print(f"  \u2192 Rendering ({args.renderer}, {reel_duration}s)...", end=" ", flush=True)

        if use_remotion:
            result = render_reel(
                reel_data, fmt, str(video_path),
                duration=reel_duration, fps=args.fps,
                meme_image_bytes=meme_bytes, clip_path=clip_path,
            )
            if not result:
                print("\u2717 (Remotion failed, falling back to moviepy)")
                use_remotion_this = False
            else:
                print("\u2713")
                use_remotion_this = True
        else:
            use_remotion_this = False

        if not use_remotion or not use_remotion_this:
            # moviepy rendering (original pipeline)
            if fmt == "video" and clip_path:
                video = compose_video_reel(reel_data, clip_path, reel_duration, args.fps)
            elif fmt == "notification":
                video = compose_notification_reel(reel_data, reel_duration, args.fps)
            elif fmt == "reddit":
                video = compose_reddit_reel(reel_data, reel_duration, args.fps)
            elif fmt == "imessage":
                video = compose_imessage_reel(reel_data, reel_duration, args.fps)
            else:
                video = compose_reel(reel_data, meme_bytes, None, reel_duration, args.fps, is_memegen=is_memegen)

            has_audio = video.audio is not None
            video.write_videofile(
                str(video_path),
                fps=args.fps,
                codec="libx264",
                audio=has_audio,
                audio_codec="aac" if has_audio else None,
                preset="medium",
                logger=None,
            )
            video.close()
            print("\u2713")

        # Clean up clip
        if clip_path:
            try:
                os.unlink(clip_path)
            except OSError:
                pass

        # Save caption
        caption_path.write_text(caption, encoding="utf-8")

        print(f"  \u2192 Saved: {video_path} + .txt")

        # Send to Telegram
        if args.telegram_token and args.telegram_chat_id:
            print("  \u2192 Sending to Telegram...", end=" ", flush=True)
            ok = send_reel(args.telegram_token, args.telegram_chat_id, str(video_path), str(caption_path))
            print("\u2713" if ok else "\u2717 (send failed)")

        print()

    if args.telegram_token and args.telegram_chat_id:
        send_message(
            args.telegram_token, args.telegram_chat_id,
            f"\u2705 All {args.count} reels delivered!",
        )

    print(f"\u2705 Done! Generated {args.count} reels in {output_dir}/")


if __name__ == "__main__":
    main()
