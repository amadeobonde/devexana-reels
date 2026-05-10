#!/usr/bin/env python3
"""Telegram bot for Devexana Reel Generator.

Commands:
  /reel     — generate 1 of every content type and send for review
  /viral N  — generate N viral reels (iconic clips)
  /slides   — generate all slideshow card sets
  /status   — check bot status

Run with: python bot.py
"""

import logging
import os
import random
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

from captions import get_caption
from clips import get_viral_clip
from config import DEFAULT_FPS
from data import generate_reel_data, reset_batch_tracking
from memes import fetch_meme_image, generate_leaderboard_image, generate_meme_with_gemini
from telegram import send_message, send_reel, send_montage
from video import compose_reel, compose_viral_reel
from scripts import generate_viral_script, generate_moody_script
from animated_formats import compose_imessage_reel, compose_reddit_reel
from montage import generate_moody_reel
from madness_montage import generate_madness_montage
from madness_content import generate_madness_content
from screenshots import generate_win_screenshot

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
GEMINI_KEY = (os.getenv("GEMINI_API_KEY") or "").strip() or None
OUTPUT_DIR = Path("./reels/")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DURATION_OPTIONS = [6, 7, 8, 10, 12]

# All video format types — 1 of each on /reel
VIDEO_FORMATS = ["viral", "meme", "reddit", "leaderboard", "imessage"]

_reel_counter = 0


def get_updates(offset: int = 0) -> list:
    """Poll Telegram for new messages."""
    try:
        resp = requests.get(
            f"https://api.telegram.org/bot{TOKEN}/getUpdates",
            params={"offset": offset, "timeout": 30},
            timeout=35,
        )
        data = resp.json()
        return data.get("result", [])
    except requests.RequestException:
        return []


def get_meme_for_reel(reel_data: dict) -> tuple:
    """Get meme image. Returns (bytes, is_memegen)."""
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


def _send_video(chat_id: str, video_path: Path, caption_path: Path, as_doc: bool = False) -> None:
    """Export and send a video reel."""
    if as_doc:
        send_montage(TOKEN, chat_id, str(video_path), str(caption_path))
    else:
        send_reel(TOKEN, chat_id, str(video_path), str(caption_path))


def generate_all_formats(chat_id: str) -> None:
    """Generate 1 of every content type and send to Telegram."""
    global _reel_counter
    reset_batch_tracking()

    total = len(VIDEO_FORMATS) + 3  # +3 for moody, madness, madness-montage
    send_message(TOKEN, chat_id, f"🤖 Generating {total} reels (1 of every type)... hang tight")

    # === STANDARD VIDEO FORMATS ===
    for fmt in VIDEO_FORMATS:
        _reel_counter += 1
        reel_data = generate_reel_data("leaderboard" if fmt == "leaderboard" else "meme")
        duration = random.choice(DURATION_OPTIONS)

        logger.info("[%d] format=%s | bot=%s", _reel_counter, fmt, reel_data["bot_name"])

        video_path = OUTPUT_DIR / f"devexana_{fmt}_{_reel_counter:03d}.mp4"
        caption_path = OUTPUT_DIR / f"devexana_{fmt}_{_reel_counter:03d}.txt"

        try:
            if fmt == "viral":
                script = generate_viral_script(GEMINI_KEY or "")
                reel_data["hook_text"] = script["hook"]
                reel_data["format"] = "viral"
                clip_path, clip_title = get_viral_clip(
                    reel_data, target_duration=duration,
                    search_override=script.get("clip_search"),
                    mute=False,
                )
                if not clip_path:
                    send_message(TOKEN, chat_id, f"⚠ viral clip failed, skipping")
                    continue
                reel_data["clip_title"] = clip_title
                caption = script.get("caption") or get_caption(GEMINI_KEY, reel_data)
                video = compose_viral_reel(reel_data, clip_path, duration, DEFAULT_FPS)
                try:
                    os.unlink(clip_path)
                except OSError:
                    pass

            elif fmt == "reddit":
                video = compose_reddit_reel(reel_data, duration, DEFAULT_FPS)
                caption = get_caption(GEMINI_KEY, reel_data)

            elif fmt == "imessage":
                video = compose_imessage_reel(reel_data, duration, DEFAULT_FPS)
                caption = get_caption(GEMINI_KEY, reel_data)

            elif fmt == "leaderboard":
                meme_bytes = None
                if GEMINI_KEY:
                    meme_bytes = generate_leaderboard_image(GEMINI_KEY, reel_data)
                if not meme_bytes:
                    meme_bytes, _ = get_meme_for_reel(reel_data)
                caption = get_caption(GEMINI_KEY, reel_data)
                video = compose_reel(reel_data, meme_bytes, None, duration, DEFAULT_FPS)

            else:  # meme
                meme_bytes, is_memegen = get_meme_for_reel(reel_data)
                caption = get_caption(GEMINI_KEY, reel_data)
                video = compose_reel(reel_data, meme_bytes, None, duration, DEFAULT_FPS, is_memegen=is_memegen)

            has_audio = video.audio is not None
            video.write_videofile(str(video_path), fps=DEFAULT_FPS, codec="libx264",
                                  audio=has_audio, audio_codec="aac" if has_audio else None,
                                  preset="medium", logger=None)
            video.close()
            caption_path.write_text(caption, encoding="utf-8")
            _send_video(chat_id, video_path, caption_path)
            logger.info("Sent %s reel", fmt)

        except Exception as e:
            logger.error("%s reel failed: %s", fmt, e)
            send_message(TOKEN, chat_id, f"⚠ {fmt} failed: {str(e)[:60]}")

    # === MOODY MONTAGE ===
    try:
        _reel_counter += 1
        send_message(TOKEN, chat_id, "🎬 Generating moody montage...")
        script = generate_moody_script(GEMINI_KEY) if GEMINI_KEY else generate_moody_script("")
        video_path = OUTPUT_DIR / f"devexana_moody_{_reel_counter:03d}.mp4"
        caption_path = OUTPUT_DIR / f"devexana_moody_{_reel_counter:03d}.txt"

        result_path = generate_moody_reel(
            quote=script["quote"],
            pnl=script.get("pnl"),
            top_hook=script["hook"],
            duration=random.choice([18, 20, 22]),
            output_path=str(video_path),
        )
        if result_path:
            caption_path.write_text(script.get("caption", ""), encoding="utf-8")
            _send_video(chat_id, video_path, caption_path, as_doc=True)
            logger.info("Sent moody montage")
        else:
            send_message(TOKEN, chat_id, "⚠ moody montage failed (check audio/clip library)")
    except Exception as e:
        logger.error("Moody montage failed: %s", e)
        send_message(TOKEN, chat_id, f"⚠ moody failed: {str(e)[:60]}")

    # === MARCH MADNESS MONTAGE ===
    try:
        _reel_counter += 1
        send_message(TOKEN, chat_id, "🏀 Generating March Madness montage...")
        video_path = OUTPUT_DIR / f"devexana_madness_montage_{_reel_counter:03d}.mp4"
        caption_path = OUTPUT_DIR / f"devexana_madness_montage_{_reel_counter:03d}.txt"

        result_path, caption = generate_madness_montage(
            api_key=GEMINI_KEY,
            duration=random.choice([18, 20, 22]),
            output_path=str(video_path),
        )
        if result_path:
            caption_path.write_text(caption, encoding="utf-8")
            _send_video(chat_id, video_path, caption_path, as_doc=True)
            logger.info("Sent madness montage")
        else:
            send_message(TOKEN, chat_id, "⚠ madness montage failed (no highlights found)")
    except Exception as e:
        logger.error("Madness montage failed: %s", e)
        send_message(TOKEN, chat_id, f"⚠ madness montage failed: {str(e)[:60]}")

    # === MARCH MADNESS SCREENSHOT ===
    try:
        _reel_counter += 1
        send_message(TOKEN, chat_id, "🏀 Generating March Madness screenshot reel...")
        video_path = OUTPUT_DIR / f"devexana_madness_{_reel_counter:03d}.mp4"
        caption_path = OUTPUT_DIR / f"devexana_madness_{_reel_counter:03d}.txt"

        content = generate_madness_content(GEMINI_KEY or "")
        screenshot_bytes = None
        if GEMINI_KEY:
            screenshot_bytes = generate_win_screenshot(GEMINI_KEY, {
                "market_name": content["market_name"],
                "pick": content["pick"],
                "cost": content["cost"],
                "payout": content["payout"],
                "date": content["date"],
            })
        if not screenshot_bytes:
            ref_path = Path(__file__).parent / "kalshi_win_screenshot.png"
            if ref_path.is_file():
                screenshot_bytes = ref_path.read_bytes()

        if screenshot_bytes:
            reel_data = generate_reel_data("meme")
            reel_data["hook_text"] = content["hook_text"]
            reel_data["sub_text"] = None
            video = compose_reel(reel_data, screenshot_bytes, None, random.choice([6, 7, 8]), DEFAULT_FPS)
            has_audio = video.audio is not None
            video.write_videofile(str(video_path), fps=DEFAULT_FPS, codec="libx264",
                                  audio=has_audio, audio_codec="aac" if has_audio else None,
                                  preset="medium", logger=None)
            video.close()
            caption_path.write_text(content.get("caption", ""), encoding="utf-8")
            send_reel(TOKEN, chat_id, str(video_path), str(caption_path))
            logger.info("Sent madness screenshot reel")
        else:
            send_message(TOKEN, chat_id, "⚠ madness screenshot failed")
    except Exception as e:
        logger.error("Madness screenshot failed: %s", e)
        send_message(TOKEN, chat_id, f"⚠ madness screenshot failed: {str(e)[:60]}")

    # === SLIDESHOW CARDS ===
    try:
        send_message(TOKEN, chat_id, "📸 Generating slideshow cards...")
        from slides import SLIDE_FORMATS, generate_slides
        slides_dir = OUTPUT_DIR / "slides"
        slides_dir.mkdir(exist_ok=True)

        for fmt_name in SLIDE_FORMATS:
            slides = generate_slides(fmt_name)
            fmt_dir = slides_dir / fmt_name
            fmt_dir.mkdir(exist_ok=True)

            send_message(TOKEN, chat_id, f"📂 {fmt_name.upper().replace('_', ' ')}")
            for i, slide in enumerate(slides):
                path = fmt_dir / f"slide_{i + 1:02d}.png"
                slide.save(str(path), "PNG", optimize=True)
                try:
                    with open(path, "rb") as f:
                        requests.post(
                            f"https://api.telegram.org/bot{TOKEN}/sendPhoto",
                            data={"chat_id": chat_id},
                            files={"photo": f},
                            timeout=30,
                        )
                except Exception:
                    pass
        logger.info("Sent all slideshow cards")
    except Exception as e:
        logger.error("Slideshow cards failed: %s", e)
        send_message(TOKEN, chat_id, f"⚠ slides failed: {str(e)[:60]}")

    send_message(TOKEN, chat_id, f"✅ Full generation complete! {total} video reels + slideshow cards delivered.")


def generate_and_send_viral(chat_id: str, count: int = 5) -> None:
    """Generate viral reels (iconic TV/movie clips) and send them."""
    global _reel_counter
    reset_batch_tracking()

    send_message(TOKEN, chat_id, f"🔥 Generating {count} viral reels... sourcing iconic clips")

    used_clips = set()
    sent = 0

    for i in range(1, count + 1):
        _reel_counter += 1
        try:
            for attempt in range(5):
                script = generate_viral_script(GEMINI_KEY or "")
                clip_key = " ".join(script.get("clip_search", "").lower().split()[:3])
                if clip_key not in used_clips:
                    used_clips.add(clip_key)
                    break

            reel_data = generate_reel_data("meme")
            reel_data["hook_text"] = script["hook"]
            reel_data["format"] = "viral"
            reel_data["clip_search"] = script.get("clip_search", "")

            clip_path, clip_title = get_viral_clip(
                reel_data, target_duration=15,
                search_override=reel_data.get("clip_search") or None,
                mute=False,
            )
            if not clip_path:
                send_message(TOKEN, chat_id, f"❌ #{i} failed — no clip found")
                continue

            video = compose_viral_reel(reel_data, clip_path, duration=15, fps=DEFAULT_FPS)

            video_path = OUTPUT_DIR / f"viral_{_reel_counter:03d}.mp4"
            caption_path = OUTPUT_DIR / f"viral_{_reel_counter:03d}.txt"

            has_audio = video.audio is not None
            video.write_videofile(str(video_path), fps=DEFAULT_FPS, codec="libx264",
                                  audio=has_audio, audio_codec="aac" if has_audio else None,
                                  preset="medium", logger=None)
            video.close()

            try:
                os.unlink(clip_path)
            except OSError:
                pass

            caption = script.get("caption", "")
            caption_path.write_text(caption, encoding="utf-8")

            send_message(TOKEN, chat_id, f"🔥 #{i}/{count} | {clip_title[:50]}")
            time.sleep(0.5)
            send_reel(TOKEN, chat_id, str(video_path), str(caption_path))
            sent += 1

            time.sleep(2)

        except Exception as e:
            logger.error("Viral reel %d failed: %s", i, e)
            send_message(TOKEN, chat_id, f"❌ #{i} error: {str(e)[:50]}")

    send_message(TOKEN, chat_id, f"✅ Viral batch done! {sent}/{count} delivered 🔥")


PIDFILE = os.path.join(os.path.dirname(__file__), ".bot.pid")


def main() -> None:
    """Run the Telegram bot — polls for commands. Only one instance allowed."""
    if not TOKEN or not CHAT_ID:
        print("ERROR: Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env")
        return

    if os.path.exists(PIDFILE):
        try:
            old_pid = int(open(PIDFILE).read().strip())
            os.kill(old_pid, 9)
            logger.info("Killed old bot process %d", old_pid)
        except (ValueError, ProcessLookupError, PermissionError):
            pass
        os.unlink(PIDFILE)

    with open(PIDFILE, "w") as f:
        f.write(str(os.getpid()))

    print("🤖 Devexana Reel Bot running...")
    print(f"   /reel    — generate 1 of every content type")
    print(f"   /viral   — generate 5 viral reels (iconic clips)")
    print(f"   /viral N — generate N viral reels (max 20)")
    print(f"   /slides  — generate slideshow cards only")
    print(f"   /status  — check bot status")
    print(f"   --- ANALYTICS ---")
    print(f"   /stats   — weekly summary")
    print(f"   /best    — top 10 reels by engagement")
    print(f"   /formats — format breakdown")
    print(f"   /posted  — mark last reel as posted to IG")
    print(f"   /skip    — mark last reel as skipped")
    print(f"   /perf V L C S Sa — log performance (views likes comments shares saves)")
    print(f"   /comp add @user saas|meme — add competitor")
    print(f"   /comp log @user url V L C — log competitor reel")
    print(f"   /comp report — competitor intel")
    print(f"   /report  — full analytics export for Claude")
    print(f"   Press Ctrl+C to stop\n")

    offset = 0
    while True:
        try:
            updates = get_updates(offset)
            for update in updates:
                offset = update["update_id"] + 1
                msg = update.get("message", {})
                text = msg.get("text", "")
                chat = msg.get("chat", {})
                sender_id = str(chat.get("id", ""))

                cmd = text.strip().lower()

                if cmd == "/reel":
                    print(f"\n/reel command from {chat.get('first_name', 'unknown')}")
                    generate_all_formats(sender_id)

                elif cmd.startswith("/viral"):
                    parts = cmd.split()
                    count = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 5
                    count = min(count, 20)
                    print(f"\n/viral {count} from {chat.get('first_name', 'unknown')}")
                    generate_and_send_viral(sender_id, count)

                elif cmd == "/slides":
                    print(f"\n/slides command from {chat.get('first_name', 'unknown')}")
                    try:
                        from slides import SLIDE_FORMATS, generate_slides
                        send_message(TOKEN, sender_id, "📸 Generating slideshow cards...")
                        slides_dir = OUTPUT_DIR / "slides"
                        slides_dir.mkdir(exist_ok=True)
                        for fmt_name in SLIDE_FORMATS:
                            slides = generate_slides(fmt_name)
                            fmt_dir = slides_dir / fmt_name
                            fmt_dir.mkdir(exist_ok=True)
                            send_message(TOKEN, sender_id, f"📂 {fmt_name.upper().replace('_', ' ')}")
                            for i, slide in enumerate(slides):
                                path = fmt_dir / f"slide_{i + 1:02d}.png"
                                slide.save(str(path), "PNG", optimize=True)
                                with open(path, "rb") as f:
                                    requests.post(
                                        f"https://api.telegram.org/bot{TOKEN}/sendPhoto",
                                        data={"chat_id": sender_id},
                                        files={"photo": f},
                                        timeout=30,
                                    )
                        send_message(TOKEN, sender_id, "✅ All slideshow cards sent!")
                    except Exception as e:
                        send_message(TOKEN, sender_id, f"⚠ slides failed: {str(e)[:60]}")

                elif cmd == "/status":
                    send_message(TOKEN, sender_id, f"🤖 Bot is running. {_reel_counter} reels generated this session.")

                # === ANALYTICS COMMANDS ===
                elif cmd == "/stats":
                    from analytics.reports import weekly_summary
                    send_message(TOKEN, sender_id, weekly_summary())

                elif cmd == "/best":
                    from analytics.reports import best_performing
                    send_message(TOKEN, sender_id, best_performing())

                elif cmd == "/formats":
                    from analytics.reports import format_breakdown
                    send_message(TOKEN, sender_id, format_breakdown())

                elif cmd == "/pickrate":
                    from analytics.reports import format_breakdown
                    send_message(TOKEN, sender_id, format_breakdown())

                elif cmd == "/posted":
                    from analytics.tracker import get_last_sent_reel, mark_posted
                    reel = get_last_sent_reel()
                    if reel:
                        mark_posted(reel["id"])
                        hook = (reel.get("hook_text") or "")[:40].replace("\n", " ")
                        send_message(TOKEN, sender_id, f"✅ Marked as posted: \"{hook}...\"")
                    else:
                        send_message(TOKEN, sender_id, "No sent reels to mark as posted.")

                elif cmd == "/skip" or cmd.startswith("/skip "):
                    from analytics.tracker import get_last_sent_reel, mark_skipped
                    reason = cmd[5:].strip() if len(cmd) > 5 else None
                    reel = get_last_sent_reel()
                    if reel:
                        mark_skipped(reel["id"], reason)
                        hook = (reel.get("hook_text") or "")[:40].replace("\n", " ")
                        send_message(TOKEN, sender_id, f"⏭ Skipped: \"{hook}...\"" + (f"\nReason: {reason}" if reason else ""))
                    else:
                        send_message(TOKEN, sender_id, "No sent reels to skip.")

                elif cmd.startswith("/perf "):
                    from analytics.tracker import get_last_posted_reel, update_performance
                    parts = cmd.split()[1:]
                    if len(parts) >= 3:
                        try:
                            views = int(parts[0])
                            likes = int(parts[1])
                            comments = int(parts[2])
                            shares = int(parts[3]) if len(parts) > 3 else 0
                            saves = int(parts[4]) if len(parts) > 4 else 0

                            reel = get_last_posted_reel()
                            if reel:
                                update_performance(reel["id"], views=views, likes=likes,
                                                   comments=comments, shares=shares, saves=saves)
                                eng = (likes + comments + shares + saves) / views if views > 0 else 0
                                send_message(TOKEN, sender_id,
                                    f"📊 Performance logged!\n"
                                    f"Views: {views:,} | Likes: {likes:,}\n"
                                    f"Comments: {comments:,} | Shares: {shares:,} | Saves: {saves:,}\n"
                                    f"Engagement rate: {eng:.2%}")
                            else:
                                send_message(TOKEN, sender_id, "No posted reel found. Use /posted first.")
                        except ValueError:
                            send_message(TOKEN, sender_id, "Usage: /perf <views> <likes> <comments> [shares] [saves]")
                    else:
                        send_message(TOKEN, sender_id, "Usage: /perf <views> <likes> <comments> [shares] [saves]")

                elif cmd.startswith("/comp add "):
                    from analytics.competitors import add_competitor
                    parts = cmd.split()[2:]
                    if len(parts) >= 2:
                        username = parts[0].lstrip("@")
                        category = parts[1] if parts[1] in ("saas", "meme") else "meme_creator"
                        if category == "meme":
                            category = "meme_creator"
                        comp_id = add_competitor(username, category)
                        if comp_id:
                            send_message(TOKEN, sender_id, f"✅ Added @{username} ({category})")
                        else:
                            send_message(TOKEN, sender_id, "Failed to add competitor.")
                    else:
                        send_message(TOKEN, sender_id, "Usage: /comp add @username saas|meme")

                elif cmd.startswith("/comp log "):
                    from analytics.competitors import log_competitor_reel
                    parts = cmd.split()[2:]
                    if len(parts) >= 4:
                        username = parts[0].lstrip("@")
                        url = parts[1]
                        try:
                            views = int(parts[2])
                            likes = int(parts[3])
                            comments = int(parts[4]) if len(parts) > 4 else 0
                            rid = log_competitor_reel(username, instagram_url=url,
                                                     views=views, likes=likes, comments=comments)
                            eng = (likes + comments) / views if views > 0 else 0
                            send_message(TOKEN, sender_id,
                                f"📝 Logged @{username} reel\n"
                                f"Views: {views:,} | Eng: {eng:.2%}")
                        except ValueError:
                            send_message(TOKEN, sender_id, "Usage: /comp log @user url views likes [comments]")
                    else:
                        send_message(TOKEN, sender_id, "Usage: /comp log @user url views likes [comments]")

                elif cmd == "/comp report":
                    from analytics.reports import competitor_report
                    send_message(TOKEN, sender_id, competitor_report())

                elif cmd == "/report":
                    from analytics.reports import advice_prompt
                    data = advice_prompt()
                    if len(data) > 4000:
                        send_message(TOKEN, sender_id, "📊 Full report too large for Telegram. Here's a summary:")
                        from analytics.reports import weekly_summary, format_breakdown
                        send_message(TOKEN, sender_id, weekly_summary())
                        send_message(TOKEN, sender_id, format_breakdown())
                    else:
                        send_message(TOKEN, sender_id, f"📊 ANALYTICS EXPORT:\n\n{data}")

        except KeyboardInterrupt:
            print("\nBot stopped.")
            break
        except Exception as e:
            logger.error("Error: %s", e)
            time.sleep(5)


if __name__ == "__main__":
    main()
