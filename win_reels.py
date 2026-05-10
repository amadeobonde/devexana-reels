#!/usr/bin/env python3
"""Win Reels — leverage real Kalshi wins as hero content.

The win screenshot IS the hook. Real proof, real money, March Madness timing.
Screen 1: Floating text + Kalshi win screenshot + engagement
Screen 2: White hook card + app screenshot + CTA

Usage:
    python win_reels.py --count 10
"""

import argparse
import logging
import os
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from moviepy import (
    AudioFileClip, ColorClip, CompositeVideoClip, ImageClip,
    concatenate_videoclips,
)
import moviepy.video.fx as vfx
from PIL import Image, ImageDraw

load_dotenv()

from config import VIDEO_WIDTH, VIDEO_HEIGHT, DEFAULT_FPS, BG_COLOR
from images import (
    _find_font, _center_text, create_cta_image, create_hook_card,
    create_overlay_hook, load_and_resize_image,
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
OUTPUT_DIR = Path(__file__).parent / "win_output"

# Win screenshots
WIN_SCREENSHOTS = [
    {
        "path": str(Path(__file__).parent / "kalshi_win_iowa.png"),
        "game": "Iowa vs Florida",
        "pick": "No · Florida (Iowa wins)",
        "cost": "$1.80",
        "payout": "$10",
        "return": "5.5x",
        "odds": "17%",
        "sport": "March Madness",
    },
    {
        "path": str(Path(__file__).parent / "kalshi_win_wichita.png"),
        "game": "Wichita St. vs Oklahoma St.",
        "pick": "Wichita St.",
        "cost": "$5.56",
        "payout": "$13",
        "return": "2.3x",
        "odds": "41%",
        "sport": "March Madness",
    },
]

# Hooks for win reels — the proof is the hook
WIN_HOOKS = [
    {"text": "THE BOT CALLED IT 🏀\n$1.80 → $10", "engage": "would you have taken this bet? 👇"},
    {"text": "$1.80 IN.\n$10 OUT.\n17% ODDS. 💰", "engage": "tag someone who needs this 😭"},
    {"text": "MY BOT BET AGAINST\nFLORIDA AT 17%\nODDS AND WON 🏀", "engage": "your bracket could never 💀"},
    {"text": "MARCH MADNESS\nBUT MAKE IT\nPROFITABLE 🏀💰", "engage": "send this to your bracket friend 😂"},
    {"text": "THE AI SAW\nSOMETHING EVERYONE\nELSE MISSED 🧠", "engage": "would you trust AI with your bets? 👇"},
    {"text": "BRO'S BOT JUST\nHIT A 5.5X ON\nMARCH MADNESS 🏀", "engage": "tag the sports bettor in your group 💀"},
    {"text": "WHILE YOU WERE\nFILLING BRACKETS\nTHE BOT WAS\nMAKING MONEY 📈", "engage": "brackets vs bots — who wins? 👇"},
    {"text": "$5.56 → $13\nON WICHITA ST.\nTHE BOT DOESN'T\nMISS 🎯", "engage": "what would you bet on next? 👇"},
    {"text": "WICHITA ST. WIN\nAT 41% ODDS.\nBOT CALLED IT. 🏀", "engage": "save this for next round 📌"},
    {"text": "2 WINS IN\nMARCH MADNESS\nAND THE BOT\nISN'T DONE YET 🔥", "engage": "follow for the next call 👀"},
    {"text": "THE BOT TRADES\nMARCH MADNESS\nBETTER THAN YOUR\nBRACKET 💀", "engage": "tag someone whose bracket is busted 😭"},
    {"text": "AI BOT vs\nMARCH MADNESS\nSCORE: BOT 2\nBRACKET 0 🏀", "engage": "is your bracket still alive? 👇"},
]

WIN_HOOKS_WICHITA = [
    {"text": "$5.56 → $13\nON WICHITA ST.\nTHE BOT DOESN'T\nMISS 🎯", "engage": "what would you bet on next? 👇"},
    {"text": "WICHITA ST. WIN\nAT 41% ODDS.\nBOT CALLED IT. 🏀", "engage": "save this for next round 📌"},
    {"text": "THE BOT PICKED\nWICHITA ST.\nBEFORE TIP-OFF 🏀", "engage": "would you have taken this? 👇"},
    {"text": "$5.56 IN.\n$13 OUT.\n2.3X RETURN.\nEASY MONEY 💰", "engage": "tag someone who bets on sports 😭"},
    {"text": "MY BOT JUST\nWON ON MARCH\nMADNESS AGAIN 🏀", "engage": "brackets are dead. bots are the future 💀"},
    {"text": "THE AI SAID\nWICHITA ST.\nEVERYONE LAUGHED.\nTHEN THIS 💰", "engage": "the bot has the last laugh 😂 tag someone"},
]

# Screen 2 hooks — contextual to what's shown
SCREEN2_WIN_HOOKS = [
    {"hook": "this is the app\nthat called it", "sub": "would you trust AI to trade? 👇"},
    {"hook": "built a bot.\nit won March Madness\nbets for me.", "sub": "save this for next round 📌"},
    {"hook": "the bot that\nbeat your bracket", "sub": "link in bio to build yours"},
    {"hook": "AI + prediction\nmarkets = this", "sub": "what would your bot trade? 👇"},
    {"hook": "real wins.\nreal money.\nbuilt in 30 seconds.", "sub": "send this to your sports friend"},
]

CAPTIONS = [
    "the bot called it. $1.80 → $10 on March Madness 🏀💰\n\nbuild yours → link in bio\n\n#devexana #kalshi #marchmadness #predictionmarkets #aitrading #ncaa",
    "AI bot just hit a 5.5x on March Madness. your bracket could never 💀🏀\n\n#devexana #kalshi #marchmadness #aitrading #predictionmarkets",
    "while you're filling brackets, the bot is filling the bag 💰🏀\n\nbuild yours → link in bio\n\n#devexana #kalshi #marchmadness #ncaa #aitrading",
    "$5.56 → $13 on Wichita St. the bot doesn't miss 🎯🏀\n\n#devexana #kalshi #marchmadness #predictionmarkets #aitrading",
    "March Madness but make it profitable 🏀💰 bot called both games\n\n#devexana #kalshi #marchmadness #aitrading #predictionmarkets",
    "brackets vs bots. who you got? 🤔🏀\n\nbot: 2-0 this round\n\n#devexana #kalshi #marchmadness #aitrading",
    "the AI saw something everyone else missed 🧠🏀 $1.80 → $10\n\nbuild yours → link in bio\n\n#devexana #kalshi #marchmadness",
    "real wins from a bot built in 30 seconds 🤖💰 March Madness edition\n\n#devexana #kalshi #marchmadness #predictionmarkets #aitrading",
]


def _pil_to_clip(pil_img, duration, start=0):
    arr = np.array(pil_img)
    clip = ImageClip(arr, transparent=True)
    return clip.with_duration(duration).with_start(start)


def is_good_screenshot(path):
    p = Path(path)
    if not p.is_file() or p.stat().st_size < 15000:
        return False
    try:
        img = Image.open(path).convert("RGB")
        if img.width < 300 or img.height < 500:
            return False
        return True
    except:
        return False


def get_screenshot_type(name):
    for key in ["home", "build", "profile", "rank"]:
        if key in name.lower():
            return key
    return "home"


def get_duration(path):
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, timeout=10)
        return float(r.stdout.strip()) if r.stdout.strip() else 0
    except:
        return 0


def _make_engage_text(text):
    font = _find_font(28, bold=False)
    temp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bbox = temp.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad = 10
    img = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    try:
        from pilmoji import Pilmoji
        from pilmoji.source import AppleEmojiSource
        with Pilmoji(img, source=AppleEmojiSource) as p:
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if dx*dx + dy*dy <= 4:
                        p.text((pad+dx, pad+dy), text, fill=(0,0,0,180), font=font)
            p.text((pad, pad), text, fill=(200,200,200,255), font=font)
    except ImportError:
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if dx*dx + dy*dy <= 4:
                    draw.text((pad+dx, pad+dy), text, fill=(0,0,0,180), font=font)
        draw.text((pad, pad), text, fill=(200,200,200,255), font=font)
    return img


def compose_screen1_win(hook_text, engage_text, win_path, duration):
    """Screen 1: Kalshi win screenshot as hero content."""
    clips = []

    bg = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=(0, 0, 0)).with_duration(duration)
    clips.append(bg)

    # Hook text at top
    hook_img = create_overlay_hook(hook_text)
    hc = _pil_to_clip(hook_img, duration, 0.0).with_position((0, 160))
    clips.append(hc)

    # Engage text
    eng_img = _make_engage_text(engage_text)
    eng_y = 160 + hook_img.height + 8
    ec = _pil_to_clip(eng_img, duration - 0.3, 0.3)
    ec = ec.with_position(((VIDEO_WIDTH - eng_img.width) // 2, eng_y))
    ec = fade_in(ec, 0.3)
    clips.append(ec)

    # CTA
    cta_img = create_cta_image()
    cta_y = VIDEO_HEIGHT - cta_img.height - 60

    # Win screenshot — centered between engage text and CTA
    img_top = eng_y + eng_img.height + 25
    img_h = cta_y - 15 - img_top

    win_bytes = Path(win_path).read_bytes()
    win_pil = load_and_resize_image(win_bytes, VIDEO_WIDTH - 60, img_h)

    wx = (VIDEO_WIDTH - win_pil.width) // 2
    wy = img_top + (img_h - win_pil.height) // 2

    wc = _pil_to_clip(win_pil, duration - 0.3, 0.3)
    wc = slide_up(wc, (wx, wy), 0.3, 60)
    wc = ken_burns_zoom(wc)
    clips.append(wc)

    # CTA
    cc = _pil_to_clip(cta_img, duration - 0.5, 0.5)
    cc = cc.with_position(((VIDEO_WIDTH - cta_img.width) // 2, cta_y))
    cc = fade_in(cc, 0.3)
    clips.append(cc)

    return CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT)).with_duration(duration)


def compose_screen2(screenshot_path, hook_data, duration):
    """Screen 2: White hook card + full app screenshot + CTA."""
    clips = []

    bg = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=BG_COLOR).with_duration(duration)
    clips.append(bg)

    hook_card = create_hook_card(hook_data["hook"], hook_data.get("sub", "link in bio"))
    hc = _pil_to_clip(hook_card, duration, 0.0).with_position((0, 0))
    clips.append(hc)

    cta_img = create_cta_image()
    cta_y = VIDEO_HEIGHT - cta_img.height - 60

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

    sc = _pil_to_clip(ss_pil, duration - 0.15, 0.15)

    def pos(t):
        e = t - 0.15
        if e < 0: return (sx, sy + 60)
        p = min(e / 0.3, 1.0)
        return (sx, sy + int(60 * (1 - (1-(1-p)**3))))

    sc = sc.with_position(pos)
    sc = sc.with_effects([vfx.CrossFadeIn(0.25)])

    def zoom(t):
        return 1.0 + 0.025 * min(t / duration, 1.0)
    sc = sc.with_effects([vfx.Resize(zoom)])
    clips.append(sc)

    cc = _pil_to_clip(cta_img, duration - 0.2, 0.2)
    cc = cc.with_position(((VIDEO_WIDTH - cta_img.width) // 2, cta_y))
    cc = fade_in(cc, 0.3)
    clips.append(cc)

    return CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT)).with_duration(duration)


def compose_win_reel(win_data, hook, screenshot_path, screen2_hook, audio_path=None):
    """Full win reel — 8s total, 4.5s win screen + 3.5s app."""
    s1_dur = 4.5
    s2_dur = 3.8  # overlap for transition

    screen1 = compose_screen1_win(hook["text"], hook["engage"], win_data["path"], s1_dur)
    screen1 = screen1.with_effects([vfx.CrossFadeOut(0.3)])

    screen2 = compose_screen2(screenshot_path, screen2_hook, s2_dur)
    screen2 = screen2.with_effects([vfx.CrossFadeIn(0.3)])

    final = concatenate_videoclips([screen1, screen2], method="compose", padding=-0.3)
    final = final.with_effects([vfx.CrossFadeOut(0.25)])

    # One music track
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

    return final


def verify_reel(video_path):
    path = Path(video_path)
    if not path.is_file():
        return False, "missing"
    size_kb = path.stat().st_size / 1024
    if size_kb < 150:
        return False, f"small ({size_kb:.0f}KB)"
    dur = get_duration(str(path))
    if dur < 4 or dur > 15:
        return False, f"duration ({dur:.1f}s)"

    # Check screen 1 — should have text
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
    except: pass

    # Check screen 2 — white card
    try:
        fp = str(path) + "_q2.png"
        subprocess.run(["ffmpeg", "-y", "-v", "quiet", "-sseof", "-1", "-i", str(path),
                       "-frames:v", "1", fp], timeout=15, capture_output=True)
        if os.path.isfile(fp):
            f = Image.open(fp).convert("RGB")
            top = f.getpixel((VIDEO_WIDTH // 2, 30))
            os.unlink(fp)
            if all(c < 150 for c in top):
                return False, "s2 no white card"
    except: pass

    return True, "passed"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--no-send", action="store_true")
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if not args.no_send and (not TOKEN or not CHAT_ID):
        print("ERROR: Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env")
        sys.exit(1)

    # Refresh screenshot cache
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    for f in _LIVE_DIR.glob("*.png"):
        dest = CACHE_DIR / f.name
        if not dest.exists() and is_good_screenshot(str(f)):
            shutil.copy2(str(f), str(dest))

    screenshots = sorted(CACHE_DIR.glob("*.png"))
    if not screenshots:
        print("ERROR: No screenshots")
        sys.exit(1)

    # Validate win screenshots exist
    valid_wins = [w for w in WIN_SCREENSHOTS if os.path.isfile(w["path"])]
    if not valid_wins:
        print("ERROR: No win screenshots found")
        sys.exit(1)

    print(f"{'=' * 50}")
    print(f"  WIN REELS — {args.count} reels")
    print(f"  {len(valid_wins)} Kalshi wins | {len(screenshots)} app screenshots")
    print(f"  QC: ON | Music: vibes/trending")
    print(f"{'=' * 50}\n")

    if not args.no_send:
        send_message(TOKEN, CHAT_ID,
            f"🏀 Win Reels starting!\n\n{args.count} March Madness win reels.\nReal wins, real proof.")

    sent = 0
    rejected = 0
    errors = 0

    for i in range(1, args.count + 1):
        output_path = str(OUTPUT_DIR / f"win_reel_{i:03d}.mp4")

        try:
            # Alternate between wins
            win = valid_wins[(i - 1) % len(valid_wins)]

            # Pick hook based on which win
            if "iowa" in win["path"].lower():
                hook = random.choice(WIN_HOOKS[:7])  # Iowa-focused hooks
            elif "wichita" in win["path"].lower():
                hook = random.choice(WIN_HOOKS_WICHITA)
            else:
                hook = random.choice(WIN_HOOKS)

            # Pick app screenshot — prefer home/profile (shows P&L)
            preferred = [s for s in screenshots if any(k in s.name for k in ["home", "profile"])]
            if not preferred:
                preferred = list(screenshots)
            screenshot = str(random.choice(preferred))

            screen2_hook = random.choice(SCREEN2_WIN_HOOKS)

            # Music
            audio_path = get_random_track(mood="vibes")
            if not audio_path:
                audio_path = get_random_track(mood="trending")
            if not audio_path:
                audio_path = get_random_track(mood="moody")

            print(f"[{i}/{args.count}] {win['game']} | {Path(screenshot).stem}")

            print(f"  → Rendering...", end=" ", flush=True)
            video = compose_win_reel(win, hook, screenshot, screen2_hook, audio_path)

            has_audio = video.audio is not None
            video.write_videofile(
                output_path, fps=DEFAULT_FPS, codec="libx264",
                audio=has_audio, audio_codec="aac" if has_audio else None,
                preset="medium", logger=None)
            video.close()
            print("✓")

            print(f"  → QC...", end=" ", flush=True)
            passed, reason = verify_reel(output_path)
            if not passed:
                print(f"✗ REJECTED: {reason}")
                rejected += 1
                try: os.unlink(output_path)
                except: pass
                continue

            size_kb = Path(output_path).stat().st_size / 1024
            print(f"✓ ({size_kb:.0f}KB)")

            # Track in analytics
            reel_id = None
            try:
                from analytics.tracker import track_reel, mark_sent
                reel_id = track_reel(
                    format="win", generator="win_reels",
                    hook_text=hook["text"],
                    engage_text=hook["engage"],
                    duration_seconds=8.3,
                    file_size_kb=size_kb,
                    clip_source=f"kalshi_win_{win['game']}",
                    audio_track=os.path.basename(audio_path) if audio_path else None,
                    output_path=output_path,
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
                        try: mark_sent(reel_id)
                        except: pass
                else:
                    print("✗ send failed")
                    errors += 1
                time.sleep(2)
            else:
                sent += 1

        except Exception as e:
            print(f"  ✗ ERROR: {e}")
            logger.exception("Win reel %d failed", i)
            errors += 1

    print(f"\n{'=' * 50}")
    print(f"  DONE — Sent: {sent} | Rejected: {rejected} | Errors: {errors}")
    print(f"{'=' * 50}")

    if not args.no_send:
        send_message(TOKEN, CHAT_ID,
            f"🏀 Win Reels done!\n\n📬 Sent: {sent}\n🚫 Rejected: {rejected}\n❌ Errors: {errors}")


if __name__ == "__main__":
    main()
