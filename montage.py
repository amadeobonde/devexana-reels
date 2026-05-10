"""Beat-synced montage generator for Devexana Reel Generator.

Creates NQtrades-style montage reels: dark clips cut on beat drops,
philosophical text overlays, P&L flashes, sandwiched between marketing bars.

Usage:
    python montage.py --audio audio_library/track.mp3 --clips 8
    python montage.py --audio audio_library/track.mp3 --text "The market rewards patience."
    python montage.py --full --count 3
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

try:
    from moviepy.editor import (
        AudioFileClip, ColorClip, CompositeVideoClip, ImageClip,
        TextClip, VideoFileClip, concatenate_videoclips,
    )
except ImportError:
    from moviepy import (
        AudioFileClip, ColorClip, CompositeVideoClip, ImageClip,
        TextClip, VideoFileClip, concatenate_videoclips,
    )

from moviepy.video.fx import CrossFadeIn, CrossFadeOut

import numpy as np

from music import detect_beats, get_random_track
from clip_library import get_random_clips
from images import create_hook_card, create_cta_image

logger = logging.getLogger(__name__)

# === DIMENSIONS ===
WIDTH = 1080
HEIGHT = 1920
FPS = 30

# Bar heights (dynamic — measured from Pillow images)
# Hook card ~290px, CTA ~280px, middle ~1350px
MIDDLE_WIDTH = 1080
MIDDLE_HEIGHT = 1350

# === COLORS ===
TOP_BAR_COLOR = (255, 255, 255)       # White
TOP_TEXT_COLOR = (17, 17, 17)          # Near-black
BOTTOM_BAR_COLOR = (26, 26, 46)       # Dark purple/navy
BOTTOM_TEXT_COLOR = (255, 255, 255)    # White
PNL_COLOR_GREEN = (0, 255, 0)         # Profit green
PNL_COLOR_RED = (255, 59, 48)         # Loss red
OVERLAY_TEXT_COLOR = (255, 255, 255)   # White

# === FONTS ===
FONT_SANS = "Arial"
FONT_SANS_BOLD = "Arial"
FONT_MONO = "Courier"

# === DEFAULT MARKETING HOOKS ===
TOP_HOOKS = [
    "Talk to a bot.\nMake money.",
    "Your bot trades\nwhile you sleep.",
    "AI doesn't have emotions.\nThat's the edge.",
    "Build a trading bot\nin 30 seconds.",
    "The market never sleeps.\nNeither does your bot.",
    "Stop trading.\nStart automating.",
    "Let AI do the hard part.",
    "One bot. No emotions.\nPure profit.",
]

BOTTOM_CTAS = [
    "devexana.com | link in bio",
    "Build your bot today \u2192 link in bio",
    "Devexana \u2014 AI-powered prediction markets",
    "Free to start. Link in bio.",
]

# === DEFAULT PHILOSOPHICAL QUOTES ===
PHILOSOPHICAL_QUOTES = [
    "If money is evil, then that building is hell.",
    "The market doesn't care about your feelings.",
    "While they sleep, the algorithm works.",
    "Normal is just broke with extra steps.",
    "Discipline is the bridge between goals and results.",
    "The best trades are the ones nobody sees coming.",
    "Risk is the price of opportunity.",
    "Silence is the trader's greatest weapon.",
    "The chart tells you everything. You just have to listen.",
    "Fear and greed. That's all it ever was.",
    "They don't understand. And that's your edge.",
    "The market is a mirror. It reflects what you bring to it.",
]


def _make_text_clip(text: str, fontsize: int, color: tuple, font: str,
                    size: tuple, duration: float, position: tuple = ("center", "center"),
                    stroke_color: Optional[str] = None, stroke_width: int = 0) -> TextClip:
    """Create a text clip with optional stroke for readability."""
    color_str = f"rgb{color}"
    try:
        clip = TextClip(
            text=text, font_size=fontsize, color=color_str,
            font=font, size=size, method="caption",
            stroke_color=stroke_color,
            stroke_width=stroke_width,
            duration=duration,
        ).with_position(position)
        return clip
    except Exception as e:
        logger.warning("TextClip failed with font %s: %s. Trying fallback.", font, e)
        clip = TextClip(
            text=text, font_size=fontsize, color=color_str,
            size=size, method="caption",
            duration=duration,
        ).with_position(position)
        return clip


def _pil_to_clip(pil_img, duration: float) -> ImageClip:
    """Convert a PIL RGBA image to a moviepy ImageClip."""
    arr = np.array(pil_img)
    clip = ImageClip(arr, transparent=True).with_duration(duration)
    return clip


def create_top_bar(text: str, duration: float) -> ImageClip:
    """Create the top bar using the existing hook card style from images.py.

    Big white card, bold text, centered — same as all other Devexana reels.
    """
    hook_img = create_hook_card(text)
    return _pil_to_clip(hook_img, duration)


def create_bottom_bar(duration: float) -> ImageClip:
    """Create the bottom bar using the existing CTA style from images.py.

    Logo + 'Build bots today' + 'devexana.com' — same as all other reels.
    """
    cta_img = create_cta_image()
    return _pil_to_clip(cta_img, duration)


def _build_montage_ffmpeg(
    audio_path: str,
    clip_paths: list[str],
    quote_text: str,
    pnl_amount: float,
    duration: float = 20.0,
) -> Optional[str]:
    """Build the montage middle using FFmpeg — reliable hard cuts, no MoviePy clip bugs.

    1. Concat clips with hard cuts on beat positions
    2. Overlay quote text and P&L with drawtext
    3. Mix in audio track
    Returns path to rendered middle mp4.
    """
    beats = detect_beats(audio_path)

    # Build cut points — every 2 beats
    if beats and len(beats) >= 4:
        beats = [b for b in beats if b < duration]
        cut_points = [0.0]
        for i in range(0, len(beats), 2):
            if beats[i] > cut_points[-1] + 0.8:
                cut_points.append(beats[i])
        if cut_points[-1] < duration:
            cut_points.append(duration)
    else:
        cut_points = [i * 1.5 for i in range(int(duration / 1.5) + 2)]
        if cut_points[-1] < duration:
            cut_points.append(duration)

    valid_clips = [p for p in clip_paths if os.path.exists(p)]
    if not valid_clips:
        logger.error("No valid clips!")
        return None

    # Step 1: Create individual trimmed segments
    seg_files = []
    seg_list_path = tempfile.NamedTemporaryFile(suffix=".txt", delete=False, mode="w")

    for i in range(len(cut_points) - 1):
        seg_dur = cut_points[i + 1] - cut_points[i]
        if seg_dur < 0.3:
            continue

        clip_path = valid_clips[i % len(valid_clips)]
        seg_out = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False).name

        # Get source clip duration
        probe = subprocess.run(
            ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", clip_path],
            capture_output=True, text=True, timeout=10,
        )
        src_dur = float(probe.stdout.strip()) if probe.stdout.strip() else 4.0

        # Random start point for variety
        max_ss = max(0, src_dur - seg_dur)
        ss = random.uniform(0, max_ss) if max_ss > 0 else 0

        cmd = [
            "ffmpeg", "-y", "-ss", f"{ss:.2f}",
            "-i", clip_path, "-t", f"{seg_dur:.2f}",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18",
            "-an", "-pix_fmt", "yuv420p", seg_out,
        ]
        subprocess.run(cmd, capture_output=True, timeout=30)

        if os.path.exists(seg_out) and os.path.getsize(seg_out) > 1000:
            seg_files.append(seg_out)
            seg_list_path.write(f"file '{seg_out}'\n")

    seg_list_path.close()

    if not seg_files:
        logger.error("No segments created!")
        return None

    # Step 2: Concat all segments
    concat_out = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False).name
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", seg_list_path.name,
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-pix_fmt", "yuv420p", concat_out,
    ]
    subprocess.run(cmd, capture_output=True, timeout=60)

    # Step 3: Add text overlays + audio
    quote_escaped = quote_text.replace("'", "\u2019").replace(":", "\\:")
    pnl_text = f"+${pnl_amount:,.2f}" if pnl_amount > 0 else f"-${abs(pnl_amount):,.2f}"
    pnl_escaped = pnl_text.replace("$", "\\$").replace(",", "\\,")
    pnl_color = "0x00FF00" if pnl_amount > 0 else "0xFF3B30"

    quote_start = duration * 0.4
    quote_end = quote_start + min(2.5, duration * 0.15)
    pnl_start = duration * 0.78
    pnl_end = pnl_start + 1.5

    final_out = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False).name

    # Font path for macOS
    font_path = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
    mono_font = "/System/Library/Fonts/Courier.dfont"

    drawtext_filters = (
        f"drawtext=text='{quote_escaped}':fontfile={font_path}:fontsize=42:"
        f"fontcolor=white:borderw=3:bordercolor=black:"
        f"x=(w-text_w)/2:y=(h-text_h)/2:"
        f"enable='between(t,{quote_start:.1f},{quote_end:.1f})',"
        f"drawtext=text='{pnl_escaped}':fontfile={font_path}:fontsize=60:"
        f"fontcolor={pnl_color}:borderw=4:bordercolor=black:"
        f"x=(w-text_w)/2:y=(h-text_h)/2:"
        f"enable='between(t,{pnl_start:.1f},{pnl_end:.1f})'"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", concat_out,
        "-i", audio_path,
        "-t", f"{duration:.1f}",
        "-vf", drawtext_filters,
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k",
        "-map", "0:v", "-map", "1:a",
        "-shortest",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        final_out,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

    # Cleanup temp files
    for f in seg_files:
        try: os.unlink(f)
        except OSError: pass
    try: os.unlink(seg_list_path.name)
    except OSError: pass
    try: os.unlink(concat_out)
    except OSError: pass

    if result.returncode != 0:
        logger.error("FFmpeg final render failed: %s", result.stderr[-300:] if result.stderr else "")
        return None

    return final_out


def create_full_reel(
    audio_path: str,
    clip_paths: list[str],
    quote_text: str,
    pnl_amount: float,
    top_hook: Optional[str] = None,
    bottom_cta: Optional[str] = None,
    duration: float = 20.0,
    output_path: Optional[str] = None,
) -> Optional[str]:
    """Create a complete sandwich reel — same layout as the OG meme reels.

    PIL hook card on top, Remotion montage where the meme goes, PIL CTA at bottom.
    Uses moviepy to composite exactly like video.py compose_reel does.
    """
    from moviepy import AudioFileClip, ColorClip, CompositeVideoClip, VideoFileClip
    from transitions import fade_in, fade_out

    if not top_hook:
        top_hook = random.choice(TOP_HOOKS)
    if not bottom_cta:
        bottom_cta = random.choice(BOTTOM_CTAS)

    logger.info("Creating reel: hook='%s' | quote='%s' | P&L=$%.2f",
                top_hook, quote_text[:40], pnl_amount)

    if not output_path:
        output_dir = Path(__file__).parent / "reels"
        output_dir.mkdir(exist_ok=True)
        output_path = str(output_dir / f"moody_{random.randint(1000, 9999)}.mp4")

    # === PIL: hook card + CTA (same as OG reels) ===
    hook_img = create_hook_card(top_hook)
    cta_img = create_cta_image()

    hook_height = hook_img.height
    cta_y = HEIGHT - 300  # same as video.py

    # Middle area — between hook and CTA, same as OG
    middle_top = hook_height
    middle_bottom = cta_y - 10
    middle_height = middle_bottom - middle_top

    # === Beat detection ===
    beats = detect_beats(audio_path)
    if beats and len(beats) >= 4:
        cut_points = [0.0]
        for i in range(0, len(beats), 2):
            if beats[i] > cut_points[-1] + 0.8 and beats[i] < duration:
                cut_points.append(beats[i])
        beat_frames = [int(t * FPS) for t in cut_points]
    else:
        beat_frames = [int(i * 1.5 * FPS) for i in range(int(duration / 1.5) + 1)]

    # === Remotion: render middle montage only ===
    valid_clips = [p for p in clip_paths if os.path.exists(p)]
    if not valid_clips:
        logger.error("No valid clips!")
        return None

    middle_path = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False).name

    from render import render_moody_montage
    middle_result = render_moody_montage(
        quote_text=quote_text,
        pnl_amount=pnl_amount,
        clip_paths=valid_clips,
        beat_cut_frames=beat_frames,
        output_path=middle_path,
        middle_height=middle_height,
        duration=duration,
        fps=FPS,
    )

    if not middle_result:
        logger.error("Remotion middle render failed")
        return None

    # === Moviepy composite — SAME approach as video.py compose_reel ===
    clips = []

    # Background (same dark bg as OG reels)
    from config import BG_COLOR
    bg = ColorClip(size=(WIDTH, HEIGHT), color=BG_COLOR)
    bg = bg.with_duration(duration)
    clips.append(bg)

    # Hook card — top, instant, no animation (same as OG)
    hook_clip = _pil_to_clip(hook_img, duration=duration)
    hook_clip = hook_clip.with_position((0, 0))
    clips.append(hook_clip)

    # Middle montage video — resize to fit middle area, same as OG does with meme
    import moviepy.video.fx as vfx
    montage_clip = VideoFileClip(middle_path)
    if montage_clip.duration > duration:
        montage_clip = montage_clip.subclipped(0, duration)
    montage_clip = montage_clip.with_duration(duration)
    # Resize to fill the middle area exactly (width stays 1080, height = middle_height)
    montage_clip = montage_clip.with_effects([vfx.Resize((WIDTH, middle_height))])
    montage_clip = montage_clip.with_position((0, middle_top))
    clips.append(montage_clip)

    # CTA — fades in early for brand exposure
    cta_start = 1.0
    cta_x = (WIDTH - cta_img.width) // 2
    cta_clip = _pil_to_clip(cta_img, duration=duration - cta_start)
    cta_clip = cta_clip.with_start(cta_start)
    cta_clip = cta_clip.with_position((cta_x, cta_y))
    cta_clip = fade_in(cta_clip, duration=0.4)
    clips.append(cta_clip)

    # Audio
    audio_clip = AudioFileClip(audio_path)
    if audio_clip.duration > duration:
        audio_clip = audio_clip.subclipped(0, duration)

    # Compose + fade out (same as OG)
    final = CompositeVideoClip(clips, size=(WIDTH, HEIGHT))
    final = final.with_duration(duration)
    final = final.with_audio(audio_clip)
    final = fade_out(final, duration=0.5)

    # Write
    final.write_videofile(
        output_path,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        preset="fast",
        bitrate="8M",
        logger=None,
    )

    # Cleanup
    final.close()
    montage_clip.close()
    audio_clip.close()
    try:
        os.unlink(middle_path)
    except OSError:
        pass

    if os.path.exists(output_path):
        logger.info("Reel saved: %s (%d bytes)", output_path, os.path.getsize(output_path))
        return output_path

    return None


def generate_moody_reel(
    audio_path: Optional[str] = None,
    clip_count: int = 12,
    quote: Optional[str] = None,
    pnl: Optional[float] = None,
    top_hook: Optional[str] = None,
    bottom_cta: Optional[str] = None,
    duration: float = 25.0,
    output_path: Optional[str] = None,
) -> Optional[str]:
    """High-level function: generate a complete moody trader reel.

    Automatically selects audio, clips, text, and P&L if not provided.
    """
    # Audio
    if not audio_path:
        audio_path = get_random_track(mood="moody")
        if not audio_path:
            logger.error("No audio tracks in library. Run: python music.py --search 'dark phonk beat'")
            return None

    # Clips
    clip_paths = get_random_clips(count=clip_count)
    if not clip_paths:
        logger.error("No clips in library. Run: python clip_library.py --fetch 5 --category all")
        return None

    # Text
    if not quote:
        quote = random.choice(PHILOSOPHICAL_QUOTES)

    # P&L
    if pnl is None:
        pnl = round(random.uniform(150, 5000), 2)

    return create_full_reel(
        audio_path=audio_path,
        clip_paths=clip_paths,
        quote_text=quote,
        pnl_amount=pnl,
        top_hook=top_hook,
        bottom_cta=bottom_cta,
        duration=duration,
        output_path=output_path,
    )


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    parser = argparse.ArgumentParser(description="Montage generator for Devexana Reels")
    parser.add_argument("--audio", help="Path to audio track")
    parser.add_argument("--clips", type=int, default=12, help="Number of clips to use")
    parser.add_argument("--text", help="Philosophical text overlay")
    parser.add_argument("--pnl", type=float, help="P&L amount to flash")
    parser.add_argument("--hook", help="Top bar marketing hook text")
    parser.add_argument("--cta", help="Bottom bar CTA text")
    parser.add_argument("--duration", type=float, default=25.0, help="Reel duration in seconds")
    parser.add_argument("--output", "-o", help="Output file path")
    parser.add_argument("--full", action="store_true", help="Generate with auto-selected audio/clips/text")
    parser.add_argument("--count", type=int, default=1, help="Number of reels to generate (with --full)")

    args = parser.parse_args()

    if args.full:
        for i in range(args.count):
            print(f"\nGenerating reel {i + 1}/{args.count}...")
            path = generate_moody_reel(
                audio_path=args.audio,
                clip_count=args.clips,
                quote=args.text,
                pnl=args.pnl,
                top_hook=args.hook,
                bottom_cta=args.cta,
                duration=args.duration,
            )
            if path:
                print(f"  Saved: {path}")
            else:
                print("  Failed. Check audio/clip library.")
        return

    if args.audio:
        path = generate_moody_reel(
            audio_path=args.audio,
            clip_count=args.clips,
            quote=args.text,
            pnl=args.pnl,
            top_hook=args.hook,
            bottom_cta=args.cta,
            duration=args.duration,
            output_path=args.output,
        )
        if path:
            print(f"Reel saved: {path}")
        else:
            print("Generation failed.")
        return

    parser.print_help()
    print("\nQuick start:")
    print("  1. python music.py --search 'dark phonk beat instrumental' --count 3")
    print("  2. python clip_library.py --fetch 5 --category all")
    print("  3. python montage.py --full --count 3")


if __name__ == "__main__":
    main()
