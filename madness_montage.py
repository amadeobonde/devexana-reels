"""March Madness highlight reel generator.

Grabs the game-winning moment from a real NCAA tournament game
(announcer call, crowd reaction, the whole thing) and slaps the
betting hook + brand CTA on top. No editing, no music overlay —
just the raw clip.

Usage:
    python madness_montage.py --full --count 1 --send
"""

import argparse
import logging
import os
import random
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

from moviepy import (
    AudioFileClip, ColorClip, CompositeVideoClip, ImageClip, VideoFileClip,
)
import moviepy.video.fx as vfx

from images import create_cta_image, create_overlay_hook
from montage import _pil_to_clip
from scripts import generate_madness_montage_script, _fallback_madness_montage_script
from transitions import fade_in, fade_out

logger = logging.getLogger(__name__)

WIDTH = 1080
HEIGHT = 1920
FPS = 30

# Games with crazy finishes — the ones with announcer moments
DRAMA_GAMES = [
    "High Point",    # game-winning layup, first ever tourney win
    "TCU",           # basket in final 4 seconds
    "VCU",           # came back from down 19, OT win
    "Kentucky",      # OT thriller
    "Texas",         # ended Dybantsa's only tournament game
]


def fetch_game_winner_clip(game: dict, clip_duration: float = 20.0) -> Optional[str]:
    """Download the game-winning moment from YouTube.

    Searches for the specific finish/game winner, grabs the last
    portion of the highlight where the announcer is going crazy.
    Keeps the original audio — that's the whole point.
    """
    winner = game.get("winner", "")
    loser = game.get("loser", "")
    score = game.get("score", "")
    narrative = game.get("narrative", "")

    # Search for the specific moment — game winner, final seconds, buzzer beater
    queries = [
        f"{winner} vs {loser} game winning shot NCAA tournament 2026",
        f"{winner} vs {loser} final minutes highlights 2026 March Madness",
        f"{winner} vs {loser} highlights NCAA March Madness 2026",
    ]

    for query in queries:
        out_tmp = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
        out_tmp.close()

        try:
            # Download enough to find the finish
            max_secs = min(int(clip_duration * 5), 300)
            cmd = [
                "yt-dlp",
                f"ytsearch1:{query}",
                "-f", "mp4[height<=1080]/best[height<=1080]",
                "--no-playlist", "--no-warnings",
                "-o", out_tmp.name,
                "--force-overwrites",
                "--socket-timeout", "20",
                "--max-filesize", "100M",
                "--download-sections", f"*0:00-0:{max_secs // 60}:{max_secs % 60:02d}",
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

            if result.returncode == 0 and os.path.exists(out_tmp.name) and os.path.getsize(out_tmp.name) > 50000:
                logger.info("Downloaded: '%s' (%d bytes)", query[:50], os.path.getsize(out_tmp.name))
                return out_tmp.name

            try:
                os.unlink(out_tmp.name)
            except OSError:
                pass

        except (subprocess.TimeoutExpired, OSError) as e:
            logger.warning("yt-dlp failed: %s", e)
            try:
                os.unlink(out_tmp.name)
            except OSError:
                pass

    return None


def extract_finish(highlight_path: str, clip_duration: float = 18.0) -> Optional[str]:
    """Extract the final moments from a highlight reel.

    The game-winner / announcer call is always near the end.
    Grabs the last N seconds, scales to 1080 wide, keeps audio.
    """
    # Get total duration
    probe = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", highlight_path],
        capture_output=True, text=True, timeout=10,
    )
    total = float(probe.stdout.strip()) if probe.stdout.strip() else 0
    if total < 5:
        return None

    # The game-winning play is usually 40-70s before the end of a highlight reel.
    # The very end is always post-game celebration, replays, outro graphics.
    # Grab from ~50s before the end to catch the actual winning play.
    end_buffer = min(25, total * 0.3)  # skip the post-game/outro section
    start = max(0, total - clip_duration - end_buffer)

    out = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False).name

    # Scale to 1080 wide, keep aspect ratio, keep audio
    cmd = [
        "ffmpeg", "-y", "-ss", f"{start:.2f}",
        "-i", highlight_path, "-t", f"{clip_duration:.1f}",
        "-vf", "scale=1080:-2:force_original_aspect_ratio=decrease",
        "-c:v", "libx264", "-preset", "fast", "-crf", "14",
        "-c:a", "aac", "-b:a", "192k",
        "-r", "30", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", out,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

    if result.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 10000:
        logger.info("Extracted finish: %.1fs from %.1fs total", clip_duration, total)
        return out

    try:
        os.unlink(out)
    except OSError:
        pass
    return None


def compose_reel(
    clip_path: str,
    hook_text: str,
    duration: float = 18.0,
    output_path: Optional[str] = None,
) -> Optional[str]:
    """Compose the final 9:16 reel.

    Blurred background fill + sharp 16:9 clip centered + hook + CTA.
    Keeps the original audio (announcer call).
    """
    if not output_path:
        output_dir = Path(__file__).parent / "reels"
        output_dir.mkdir(exist_ok=True)
        output_path = str(output_dir / f"madness_{random.randint(1000, 9999)}.mp4")

    # === Build blurred 9:16 background from the clip ===
    bg_path = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False).name
    subprocess.run([
        "ffmpeg", "-y", "-i", clip_path,
        "-vf", (
            "scale=-2:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,"
            "boxblur=25:25,"
            "eq=brightness=-0.15:contrast=0.75"
        ),
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-an", "-r", "30", "-pix_fmt", "yuv420p", bg_path,
    ], capture_output=True, timeout=120)

    # === Load clips ===
    main_clip = VideoFileClip(clip_path)
    actual_duration = min(duration, main_clip.duration)

    clips = []

    # 1. Blurred background
    if os.path.exists(bg_path) and os.path.getsize(bg_path) > 1000:
        bg_clip = VideoFileClip(bg_path)
        if bg_clip.duration > actual_duration:
            bg_clip = bg_clip.subclipped(0, actual_duration)
        clips.append(bg_clip)
    else:
        bg = ColorClip(size=(WIDTH, HEIGHT), color=(0, 0, 0)).with_duration(actual_duration)
        clips.append(bg)
        bg_clip = None

    # 2. Sharp clip centered (16:9 in 9:16)
    clip_h = main_clip.size[1]  # actual height after scaling
    video_y = (HEIGHT - clip_h) // 2
    main_clip = main_clip.subclipped(0, actual_duration) if main_clip.duration > actual_duration else main_clip
    main_clip = main_clip.with_position((0, video_y))
    clips.append(main_clip)

    # 3. Hook text
    hook_img = create_overlay_hook(hook_text)
    hook_y = 250
    hook_clip = _pil_to_clip(hook_img, duration=actual_duration)
    hook_clip = hook_clip.with_position((0, hook_y))
    clips.append(hook_clip)

    # 4. CTA
    cta_img = create_cta_image()
    cta_y = HEIGHT - cta_img.height - 120
    cta_start = min(1.5, actual_duration * 0.1)
    cta_x = (WIDTH - cta_img.width) // 2
    cta_clip = _pil_to_clip(cta_img, duration=actual_duration - cta_start)
    cta_clip = cta_clip.with_start(cta_start)
    cta_clip = cta_clip.with_position((cta_x, cta_y))
    cta_clip = fade_in(cta_clip, duration=0.4)
    clips.append(cta_clip)

    # 5. Keep original audio (the announcer call)
    audio_clip = main_clip.audio
    if not audio_clip:
        audio_clip = AudioFileClip(clip_path)
    if audio_clip.duration > actual_duration:
        audio_clip = audio_clip.subclipped(0, actual_duration)

    final = CompositeVideoClip(clips, size=(WIDTH, HEIGHT))
    final = final.with_duration(actual_duration)
    final = final.with_audio(audio_clip)
    final = fade_out(final, duration=0.5)

    final.write_videofile(
        output_path, fps=FPS, codec="libx264",
        audio_codec="aac", preset="fast", bitrate="12M", logger=None,
    )

    # Cleanup
    final.close()
    main_clip.close()
    hook_clip.close()
    cta_clip.close()
    if bg_clip:
        bg_clip.close()
    for f in [bg_path]:
        try:
            os.unlink(f)
        except OSError:
            pass

    if os.path.exists(output_path):
        logger.info("Reel saved: %s (%d bytes)", output_path, os.path.getsize(output_path))
        return output_path
    return None


def generate_madness_montage(
    api_key: Optional[str] = None,
    duration: float = 18.0,
    output_path: Optional[str] = None,
    clip_count: int = 12,
) -> tuple[Optional[str], str]:
    """Generate a March Madness game-winner reel.

    Finds a dramatic game, grabs the finish with the announcer call,
    slaps hook + CTA on it. Simple.
    """
    script = generate_madness_montage_script(api_key) if api_key else _fallback_madness_montage_script()
    game = script.get("game", {})
    winner = game.get("winner", "Unknown")
    loser = game.get("loser", "Unknown")

    # Build hook: "we took [winner] at [price]¢"
    prices = script.get("prices") or {}
    buy_price = prices.get("buy_price", random.randint(8, 45))
    profit = prices.get("profit", round(random.uniform(5, 50), 2))
    hook = f"we took {winner}\nat {buy_price}\u00a2 \U0001f480"

    # Build a real caption with hashtags — copy-pastable for IG
    score = game.get("score", "")
    seed_w = game.get("winner_seed", "")
    seed_l = game.get("loser_seed", "")
    upset = game.get("upset", False)
    narrative = game.get("narrative", "")

    caption_lines = []
    if upset:
        caption_lines.append(f"#{seed_w} {winner} over #{seed_l} {loser} {score}. the bot bought at {buy_price}\u00a2 and cashed out +${profit:.2f} \U0001f480")
    else:
        caption_lines.append(f"{winner} {score} over {loser}. bot had it at {buy_price}\u00a2. +${profit:.2f} \U0001f916")

    if narrative:
        caption_lines.append(f"{narrative}.")

    caption_lines.append("")
    caption_lines.append("build your bot \u2192 link in bio")
    caption_lines.append("")
    caption_lines.append("#marchmadness #ncaatournament #devexana #sportsbetting #fyp")

    caption = "\n".join(caption_lines)

    logger.info("Game: %s vs %s | Hook: %s", winner, loser, hook.replace('\n', ' '))

    # Download the highlight reel
    highlight_path = fetch_game_winner_clip(game, clip_duration=duration)
    if not highlight_path:
        logger.error("Could not find highlights")
        return None, ""

    # Extract the finish (last N seconds = the game winner moment)
    finish_path = extract_finish(highlight_path, clip_duration=duration)

    # Clean up the full download
    try:
        os.unlink(highlight_path)
    except OSError:
        pass

    if not finish_path:
        logger.error("Could not extract finish")
        return None, ""

    # Compose the reel
    video_path = compose_reel(
        clip_path=finish_path,
        hook_text=hook,
        duration=duration,
        output_path=output_path,
    )

    try:
        os.unlink(finish_path)
    except OSError:
        pass

    return video_path, caption


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    parser = argparse.ArgumentParser(description="March Madness game-winner reel generator")
    parser.add_argument("--full", action="store_true", help="Generate with auto-selected content")
    parser.add_argument("--count", type=int, default=1, help="Number of reels")
    parser.add_argument("--duration", type=float, default=18.0, help="Clip duration in seconds")
    parser.add_argument("--output", "-o", help="Output directory")
    parser.add_argument("--send", action="store_true", help="Send to Telegram")

    args = parser.parse_args()

    api_key = (os.getenv("GEMINI_API_KEY") or "").strip() or None
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "")

    if not args.full:
        parser.print_help()
        return

    output_dir = Path(args.output) if args.output else Path(__file__).parent / "reels"
    output_dir.mkdir(parents=True, exist_ok=True)

    print("\U0001f3c0 March Madness Game-Winner Reel Generator")
    print("\u2501" * 45)

    for i in range(1, args.count + 1):
        print(f"\n[{i}/{args.count}] Generating...")
        video_path = str(output_dir / f"madness_montage_{i:03d}.mp4")

        result_path, caption = generate_madness_montage(
            api_key=api_key, duration=args.duration, output_path=video_path,
        )

        if result_path:
            print(f"  \u2713 Saved: {result_path}")
            cap_path = Path(result_path).with_suffix(".txt")
            cap_path.write_text(caption, encoding="utf-8")

            if args.send and token and chat_id:
                from telegram import send_message, send_montage
                print("  \u2192 Sending to Telegram...", end=" ", flush=True)
                send_message(token, chat_id, f"\U0001f3c0 MARCH MADNESS #{i}")
                ok = send_montage(token, chat_id, result_path, str(cap_path))
                print("\u2713" if ok else "\u2717")
        else:
            print("  \u2717 Failed.")

    print("\n\u2705 Done!")


if __name__ == "__main__":
    main()
