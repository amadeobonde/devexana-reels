#!/usr/bin/env python3
"""Remix Reels v3 — optimized for retention.

Based on frame-by-frame review + market research:
- 7-8s total (max completion rate)
- Screen 1: 4s meme intro (proven hooks)
- Screen 2: 3-4s app showcase (white hook card back, full screenshot, CTA)
- INSTANT transition (0.3s cross-dissolve, no dead frames)
- ONE music track (vibes/trending)
- No bridge screen (was a retention killer)

Usage:
    python remix_reels.py --count 50
"""

import argparse
import json
import logging
import os
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

import numpy as np
from dotenv import load_dotenv
from moviepy import (
    AudioFileClip, ColorClip, CompositeVideoClip, ImageClip,
    VideoFileClip, concatenate_videoclips,
)
import moviepy.video.fx as vfx
from PIL import Image, ImageDraw, ImageFont

load_dotenv()

from config import VIDEO_WIDTH, VIDEO_HEIGHT, DEFAULT_FPS, BG_COLOR
from images import (
    _find_font, _center_text, create_cta_image, create_hook_card,
)
from music import get_random_track
from telegram import send_message, send_document
from transitions import fade_in, slide_up, ken_burns_zoom

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

_LIVE_DIR = Path(os.path.expanduser("~/Desktop/devexana-screenshots"))
CACHE_DIR = Path(__file__).parent / "screenshot_cache"
SOURCE_DIR = Path(__file__).parent / "screenshot_output"
OUTPUT_DIR = Path(__file__).parent / "remix_output"

MIN_FILE_SIZE_KB = 150

# Research-backed timing: 7-8s total, 55% meme / 45% app
# Meme section longer to build engagement before transition
# App section short and punchy — just enough to register
REEL_DURATION = 8
SCREEN1_RATIO = 0.55  # ~4.4s meme, ~3.6s app


# =============================================
# SCREEN 2 HOOKS — white card text, contextual
# =============================================

SCREEN2_HOOKS = {
    "home": [
        {"hook": "this is what passive\nincome actually\nlooks like", "sub": "would you let a bot trade for you? 👇"},
        {"hook": "the dashboard\ndoesn't lie", "sub": "save this for later 📌"},
        {"hook": "every bot. green.\nzero effort.", "sub": "could you do this manually? 🤔"},
        {"hook": "real P&L.\nreal bots.\nzero stress.", "sub": "send this to your trading buddy"},
        {"hook": "my bots are printing\nwhile I sleep", "sub": "bull or bear on AI trading? 👇"},
    ],
    "build": [
        {"hook": "30 seconds.\nno code.\nreal money.", "sub": "would you build one? yes or no 👇"},
        {"hook": "just talk to AI.\nit builds the bot.", "sub": "save this if you'd try it 📌"},
        {"hook": "the bot builder\nhits different", "sub": "could you describe a strategy? 🤔"},
        {"hook": "describe your strategy.\nAI handles the rest.", "sub": "what would your bot trade? 👇"},
    ],
    "profile": [
        {"hook": "the numbers speak\nfor themselves", "sub": "would you trust AI with your money? 👇"},
        {"hook": "this could be\nyour profile", "sub": "save this for when you're ready 📌"},
        {"hook": "real stats.\nreal bots.\nreal money.", "sub": "send this to someone who trades"},
        {"hook": "85% win rate.\nzero stress.", "sub": "better than your portfolio? be honest 👇"},
    ],
    "rank": [
        {"hook": "can your bot make\nthe leaderboard?", "sub": "what would you name your bot? 👇"},
        {"hook": "the top bots are\ngoing crazy this week", "sub": "which bot would you copy? 👇"},
        {"hook": "these bots are\nbuilt different", "sub": "save this leaderboard 📌"},
        {"hook": "real competition.\nreal money.", "sub": "could you beat these bots? 🤔"},
    ],
}

CAPTIONS = [
    "the bots don't sleep. neither does the bag. 💰\n\nbuild yours in 30 seconds → link in bio\n\n#devexana #kalshi #predictionmarkets #aitrading #passiveincome",
    "built a bot. went to sleep. woke up to this. 🤖\n\n#devexana #kalshi #predictionmarkets #ai #sideHustle",
    "when AI trades better than your finance degree 📈\n\n#devexana #aitrading #predictionmarkets #kalshi",
    "stop trading manually. let the robot cook. 🔥\n\n#devexana #kalshi #predictionmarkets #passiveincome",
    "30 seconds. no code. real P&L. 💸\n\nbuild yours → link in bio\n\n#devexana #kalshi #tradingbot",
    "every friend group has that one Kalshi degen 🎰 tag them\n\n#devexana #kalshi #predictionmarkets",
    "passive income but make it actually passive 😴💰\n\n#devexana #kalshi #predictionmarkets",
    "the bot just closed another trade. I just woke up. we are not the same. 😎\n\n#devexana #kalshi",
    "plot twist: the best trader in the room is a chatbot 🤖\n\n#devexana #kalshi #predictionmarkets",
    "prediction markets + AI bots = cheat code 🎮\n\n#devexana #kalshi #predictionmarkets",
    "this app is doing what my finance degree couldn't 📚💀\n\n#devexana #kalshi #aitrading",
    "told AI my strategy. it built the bot. I went back to sleep. 🤷‍♂️\n\n#devexana #kalshi",
    "if you're still trading manually in 2026 we need to talk 💀\n\n#devexana #kalshi #aitrading",
]


# =============================================
# HELPERS
# =============================================

def _pil_to_clip(pil_img, duration, start=0):
    arr = np.array(pil_img)
    clip = ImageClip(arr, transparent=True)
    return clip.with_duration(duration).with_start(start)


def get_screenshot_type(name):
    for key in ["home", "build", "profile", "rank"]:
        if key in name.lower():
            return key
    return "home"


def is_good_screenshot(path):
    p = Path(path)
    if not p.is_file() or p.stat().st_size < 15000:
        return False
    try:
        img = Image.open(path).convert("RGB")
        if img.width < 300 or img.height < 500:
            return False
        colors = img.getcolors(maxcolors=500)
        if colors is not None and len(colors) < 80:
            return False
        return True
    except:
        return False


def get_duration(path):
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, timeout=10)
        return float(r.stdout.strip()) if r.stdout.strip() else 0
    except:
        return 0


def extract_intro(source_path, output_path, target_dur):
    """Extract first N seconds of source reel, strip audio."""
    try:
        subprocess.run([
            "ffmpeg", "-y", "-v", "quiet",
            "-i", str(source_path),
            "-t", str(target_dur),
            "-c:v", "libx264", "-preset", "medium",
            "-an",
            str(output_path),
        ], timeout=30, capture_output=True)
        return os.path.isfile(output_path)
    except:
        return False


# =============================================
# SCREEN 2: White hook card + FULL screenshot + CTA
# (Back to the clean format that works)
# =============================================

def compose_screen2(screenshot_path, hook_data, duration):
    """Screen 2: white hook card at top + full app screenshot + CTA at bottom.

    This is the format that looked good — structured, clean, professional.
    """
    clips = []

    # Dark bg
    bg = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=BG_COLOR).with_duration(duration)
    clips.append(bg)

    # White hook card at top — gives structure and context
    hook_card = create_hook_card(hook_data["hook"], hook_data.get("sub", "link in bio"))
    hc = _pil_to_clip(hook_card, duration, 0.0).with_position((0, 0))
    clips.append(hc)

    # CTA at bottom — same exact one from images.py
    cta_img = create_cta_image()
    cta_y = VIDEO_HEIGHT - cta_img.height - 60

    # Screenshot — FULL image, scale to fit (never crop aggressively)
    ss_top = hook_card.height
    ss_area_h = cta_y - 10 - ss_top

    ss_pil = Image.open(screenshot_path).convert("RGBA")
    w_r = VIDEO_WIDTH / ss_pil.width
    h_r = ss_area_h / ss_pil.height
    scale = min(w_r, h_r)
    nw, nh = int(ss_pil.width * scale), int(ss_pil.height * scale)
    ss_pil = ss_pil.resize((nw, nh), Image.LANCZOS)

    sx = (VIDEO_WIDTH - nw) // 2
    sy = ss_top + (ss_area_h - nh) // 2

    # Slide up entry — immediate, no delay
    sc = _pil_to_clip(ss_pil, duration - 0.15, 0.15)

    slide_dur = 0.3

    def pos(t):
        e = t - 0.15
        if e < 0:
            return (sx, sy + 60)
        p = min(e / slide_dur, 1.0)
        eased = 1 - (1 - p) ** 3
        return (sx, sy + int(60 * (1 - eased)))

    sc = sc.with_position(pos)
    sc = sc.with_effects([vfx.CrossFadeIn(0.25)])

    # Subtle Ken Burns
    def zoom(t):
        return 1.0 + 0.025 * min(t / duration, 1.0)
    sc = sc.with_effects([vfx.Resize(zoom)])
    clips.append(sc)

    # CTA — appears immediately (no delay on short reels)
    cc = _pil_to_clip(cta_img, duration - 0.2, 0.2)
    cc = cc.with_position(((VIDEO_WIDTH - cta_img.width) // 2, cta_y))
    cc = fade_in(cc, 0.3)
    clips.append(cc)

    return CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT)).with_duration(duration)


# =============================================
# STITCH: intro + screen 2 + one music track
# =============================================

def stitch_reel(intro_path, screenshot_path, hook_data, audio_path=None, output_path=None):
    """Quick cross-dissolve stitch. No dead frames."""
    intro = VideoFileClip(intro_path)
    intro_dur = intro.duration

    # Screen 2 slightly longer to overlap with transition
    s2_dur = intro_dur + 0.3

    screen2 = compose_screen2(screenshot_path, hook_data, s2_dur)

    # Fast cross-dissolve — 0.3s, no dead frames
    intro_out = intro.with_effects([vfx.CrossFadeOut(0.3)])
    screen2_in = screen2.with_effects([vfx.CrossFadeIn(0.3)])

    final = concatenate_videoclips([intro_out, screen2_in], method="compose", padding=-0.3)
    final = final.with_effects([vfx.CrossFadeOut(0.25)])

    # ONE music track across everything
    if audio_path and os.path.isfile(audio_path):
        try:
            import moviepy.audio.fx as afx
            audio = AudioFileClip(audio_path)
            total_dur = final.duration
            if audio.duration > total_dur:
                max_s = max(0, audio.duration - total_dur - 5)
                st = random.uniform(0, max_s) if max_s > 0 else 0
                audio = audio.subclipped(st, st + total_dur)
            effects = []
            if hasattr(afx, 'AudioFadeIn'):
                effects.append(afx.AudioFadeIn(0.2))
            if hasattr(afx, 'AudioFadeOut'):
                effects.append(afx.AudioFadeOut(0.4))
            if effects:
                audio = audio.with_effects(effects)
            final = final.with_audio(audio)
        except Exception as e:
            logger.warning("Audio failed: %s", e)

    if output_path:
        has_audio = final.audio is not None
        final.write_videofile(
            output_path, fps=DEFAULT_FPS, codec="libx264",
            audio=has_audio, audio_codec="aac" if has_audio else None,
            preset="medium", logger=None)
        final.close()
        intro.close()

    return output_path


# =============================================
# QUALITY GATE — checks both screens
# =============================================

def verify_reel(video_path):
    path = Path(video_path)
    if not path.is_file():
        return False, "missing"

    size_kb = path.stat().st_size / 1024
    if size_kb < MIN_FILE_SIZE_KB:
        return False, f"small ({size_kb:.0f}KB)"

    dur = get_duration(str(path))
    if dur < 4 or dur > 15:
        return False, f"duration ({dur:.1f}s)"

    # Screen 1 at 1s — should have text visible
    try:
        fp = str(path) + "_q1.png"
        subprocess.run(["ffmpeg", "-y", "-v", "quiet", "-ss", "1", "-i", str(path),
                       "-frames:v", "1", fp], timeout=15, capture_output=True)
        if os.path.isfile(fp):
            f = Image.open(fp).convert("RGB")
            arr = np.array(f)
            bright = np.sum(arr > 200) / arr.size
            os.unlink(fp)
            if bright < 0.003:
                return False, "s1 no text"
    except:
        pass

    # Screen 2 near end — should have white hook card at top
    try:
        fp = str(path) + "_q2.png"
        subprocess.run(["ffmpeg", "-y", "-v", "quiet", "-sseof", "-1", "-i", str(path),
                       "-frames:v", "1", fp], timeout=15, capture_output=True)
        if os.path.isfile(fp):
            f = Image.open(fp).convert("RGB")
            # Top should be white (the hook card)
            top = f.getpixel((VIDEO_WIDTH // 2, 30))
            if all(c < 150 for c in top):
                os.unlink(fp)
                return False, "s2 no white card"
            # Middle should have screenshot content (not blank)
            mid = f.crop((100, 400, VIDEO_WIDTH - 100, VIDEO_HEIGHT - 400))
            colors = mid.getcolors(maxcolors=300)
            if colors and len(colors) < 20:
                os.unlink(fp)
                return False, "s2 blank"
            os.unlink(fp)
    except:
        pass

    return True, "passed"


# =============================================
# MAIN
# =============================================

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=50)
    parser.add_argument("--no-send", action="store_true")
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if not args.no_send and (not TOKEN or not CHAT_ID):
        print("ERROR: Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env")
        sys.exit(1)

    # Refresh screenshot cache
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    for old in CACHE_DIR.glob("*.png"):
        old.unlink()
    cached = 0
    for f in _LIVE_DIR.glob("*.png"):
        if is_good_screenshot(str(f)):
            shutil.copy2(str(f), str(CACHE_DIR / f.name))
            cached += 1
    print(f"Cached {cached} quality screenshots")

    # Source reels
    source_reels = sorted(SOURCE_DIR.glob("ss_reel_*.mp4"))
    source_reels = [r for r in source_reels if r.stat().st_size > 100000]
    if not source_reels:
        print("ERROR: No source reels in screenshot_output/")
        sys.exit(1)

    screenshots = sorted(CACHE_DIR.glob("*.png"))
    ss_by_type = {}
    for ss in screenshots:
        t = get_screenshot_type(ss.name)
        ss_by_type.setdefault(t, []).append(str(ss))

    print(f"Sources: {len(source_reels)} intros | Screenshots: {', '.join(f'{k}={len(v)}' for k, v in ss_by_type.items())}")

    # Select — spread evenly
    selected = random.sample(source_reels, min(args.count, len(source_reels)))
    if len(selected) < args.count:
        selected += random.choices(source_reels, k=args.count - len(selected))
    random.shuffle(selected)

    # Target screen 1 duration: ~4s for an 8s total reel
    s1_target = REEL_DURATION * SCREEN1_RATIO

    print(f"\n{'=' * 50}")
    print(f"  REMIX v3 — {args.count} reels")
    print(f"  {REEL_DURATION}s total | {s1_target:.0f}s meme + {REEL_DURATION - s1_target:.0f}s app")
    print(f"  White hook card: ON | QC: ON")
    print(f"  Music: vibes/trending")
    print(f"{'=' * 50}\n")

    if not args.no_send:
        send_message(TOKEN, CHAT_ID,
            f"🎬 Remix v3 — {args.count} reels\n\n"
            f"Optimized for retention: {REEL_DURATION}s, fast transitions, white hook cards.\n"
            f"QC ON. Music: vibes/trending.")

    sent = 0
    rejected = 0
    errors = 0
    used_ss = {}
    tmp_dir = OUTPUT_DIR / "tmp"
    tmp_dir.mkdir(exist_ok=True)

    for i, source in enumerate(selected, 1):
        output_path = str(OUTPUT_DIR / f"remix_{i:03d}.mp4")

        try:
            dur = get_duration(str(source))
            if dur < 4:
                continue

            # Extract intro — target s1_target seconds
            actual_s1 = min(s1_target, dur / 2)
            intro_path = str(tmp_dir / f"intro_{i:03d}.mp4")
            if not extract_intro(str(source), intro_path, actual_s1):
                continue

            # Pick screenshot — cycle types, minimize reuse
            all_types = list(ss_by_type.keys())
            ss_type = all_types[i % len(all_types)]
            candidates = ss_by_type.get(ss_type, list(screenshots))
            candidates.sort(key=lambda s: used_ss.get(Path(s).name, 0))
            screenshot = candidates[0]
            used_ss[Path(screenshot).name] = used_ss.get(Path(screenshot).name, 0) + 1

            hook_data = random.choice(SCREEN2_HOOKS.get(ss_type, SCREEN2_HOOKS["home"]))

            # Music — vibes/trending
            audio_path = get_random_track(mood="vibes")
            if not audio_path:
                audio_path = get_random_track(mood="trending")
            if not audio_path:
                audio_path = get_random_track(mood="moody")

            ss_name = Path(screenshot).stem
            print(f"[{i}/{len(selected)}] {source.name} + {ss_name} [{ss_type}]")

            print(f"  → Stitching...", end=" ", flush=True)
            stitch_reel(intro_path, screenshot, hook_data, audio_path, output_path)
            print("✓")

            try:
                os.unlink(intro_path)
            except:
                pass

            print(f"  → QC...", end=" ", flush=True)
            passed, reason = verify_reel(output_path)
            if not passed:
                print(f"✗ REJECTED: {reason}")
                rejected += 1
                try:
                    os.unlink(output_path)
                except:
                    pass
                continue

            size_kb = Path(output_path).stat().st_size / 1024
            print(f"✓ ({size_kb:.0f}KB)")

            # Track in analytics
            reel_id = None
            try:
                from analytics.tracker import track_reel, mark_sent
                reel_id = track_reel(
                    format="remix", generator="remix_reels",
                    hook_text=hook_data.get("hook", ""),
                    engage_text=hook_data.get("sub", ""),
                    duration_seconds=get_duration(output_path),
                    file_size_kb=size_kb,
                    screenshot_type=ss_type,
                    audio_track=os.path.basename(audio_path) if audio_path else None,
                    output_path=output_path,
                    screen2_hook=hook_data.get("hook", ""),
                )
            except Exception:
                pass

            if not args.no_send:
                print(f"  → Sending...", end=" ", flush=True)
                caption = random.choice(CAPTIONS)
                ok = send_document(TOKEN, CHAT_ID, output_path, caption[:1024])
                if ok:
                    sent += 1
                    print(f"✓ (#{sent})")
                    if reel_id:
                        try:
                            mark_sent(reel_id)
                        except Exception:
                            pass
                else:
                    print("✗ send failed")
                    errors += 1
                time.sleep(2)
            else:
                sent += 1

        except Exception as e:
            print(f"  ✗ ERROR: {e}")
            logger.exception("Remix %d failed", i)
            errors += 1

    try:
        shutil.rmtree(str(tmp_dir), ignore_errors=True)
    except:
        pass

    print(f"\n{'=' * 50}")
    print(f"  DONE — Sent: {sent} | Rejected: {rejected} | Errors: {errors}")
    print(f"{'=' * 50}")

    if not args.no_send:
        send_message(TOKEN, CHAT_ID,
            f"✅ Remix v3 done!\n\n📬 Sent: {sent}\n🚫 Rejected: {rejected}\n❌ Errors: {errors}\n\nWake up and post! 🔥")


if __name__ == "__main__":
    main()
