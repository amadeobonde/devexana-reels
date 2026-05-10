#!/usr/bin/env python3
"""Viral relatable meme reels — no branding, pure engagement.

Usage:
    python viral_memes.py --count 1 --output ./output/
    python viral_memes.py --count 5
"""

import argparse
import logging
import os
import random
import sys
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Hook library — pure relatable content, zero brand mentions
# ---------------------------------------------------------------------------

VIRAL_HOOKS = [
    # --- developer life ---
    {
        "hook": "being a dev is just\ngoogling errors\nwith confidence 😭",
        "sub": None,
        "templates": ["rollsafe", "drake", "gru"],
        "meme_top": "me: i have no idea what im doing",
        "meme_bottom": "also me: senior dev energy",
    },
    {
        "hook": '"works on my machine" 🙂',
        "sub": None,
        "templates": ["fine", "facepalm", "joker"],
        "meme_top": "works on my machine",
        "meme_bottom": "ship it its a feature",
    },
    {
        "hook": "my code at 3am: ✅\nmy code at 9am: ❓",
        "sub": None,
        "templates": ["drake", "rollsafe", "gru"],
        "meme_top": "me: this makes perfect sense",
        "meme_bottom": "me 6 hours later:",
    },
    {
        "hook": "the test passed locally.\nthat's good enough. 😌",
        "sub": None,
        "templates": ["fine", "joker", "chosen"],
        "meme_top": "local tests: all green",
        "meme_bottom": "prod at 2am:",
    },
    {
        "hook": "me: i'll just fix\none small bug 🤡",
        "sub": "(3 hours later)",
        "templates": ["gru", "exit", "drake"],
        "meme_top": "fix one bug",
        "meme_bottom": "find 7 more bugs",
    },
    {
        "hook": "copy-pasting from stack overflow\nlike a professional 💼",
        "sub": None,
        "templates": ["rollsafe", "buzz", "interesting"],
        "meme_top": "if i copy paste",
        "meme_bottom": "and it works am i really copying",
    },
    {
        "hook": "it compiled.\ni don't know why\nbut it compiled. 🙏",
        "sub": None,
        "templates": ["chosen", "joker", "doge"],
        "meme_top": "code: should not work",
        "meme_bottom": "code: works anyway",
    },
    {
        "hook": "my senior dev explaining\nwhy we can't use that library 🤓",
        "sub": "(45 minute meeting about a 3-line fix)",
        "templates": ["mordor", "interesting", "facepalm"],
        "meme_top": "one does not simply",
        "meme_bottom": "use the npm package everyone uses",
    },
    # --- procrastination / productivity ---
    {
        "hook": "me at 10pm: i'll start\nthe project tomorrow\nme at 11:59pm: 😰",
        "sub": None,
        "templates": ["gru", "drake", "exit"],
        "meme_top": "i work best under pressure",
        "meme_bottom": "the pressure: due in 1 minute",
    },
    {
        "hook": "the amount i planned\nvs the amount i did 📊",
        "sub": None,
        "templates": ["stonks", "drake", "buzz"],
        "meme_top": "my to-do list on monday",
        "meme_bottom": "what actually happened",
    },
    {
        "hook": "me convincing myself\nthat resting counts\nas being productive 😇",
        "sub": None,
        "templates": ["rollsafe", "interesting", "fry"],
        "meme_top": "im not being lazy",
        "meme_bottom": "im recharging",
    },
    {
        "hook": "my productivity\nbefore vs after\nopening twitter 💀",
        "sub": None,
        "templates": ["drake", "stonks", "gru"],
        "meme_top": "me: gonna be so productive today",
        "meme_bottom": "twitter: allow me to introduce myself",
    },
    # --- sleep ---
    {
        "hook": "3am me making\nlife changing decisions 🌙",
        "sub": "9am me: what was i thinking",
        "templates": ["rollsafe", "joker", "interesting"],
        "meme_top": "3am brain: you should message them",
        "meme_bottom": "3am brain: also redesign your life",
    },
    {
        "hook": "my alarm: 6am ⏰\nme: 10am\nalso me: why am i tired",
        "sub": None,
        "templates": ["drake", "fine", "gru"],
        "meme_top": "set 6 alarms",
        "meme_bottom": "woke up late anyway",
    },
    {
        "hook": '"just one more episode"\ni said at midnight 😭',
        "sub": "(it is now 4am)",
        "templates": ["joker", "rollsafe", "chosen"],
        "meme_top": "me: ill sleep at 11",
        "meme_bottom": "netflix: next episode in 3 seconds",
    },
    {
        "hook": "me vs my sleep\nschedule at war 😴",
        "sub": "the sleep schedule is winning",
        "templates": ["drake", "gru", "stonks"],
        "meme_top": "healthy sleep schedule",
        "meme_bottom": "doomscrolling til 3am",
    },
    # --- social anxiety / people ---
    {
        "hook": "when someone cancels\nplans and i pretend\nto be disappointed 😌",
        "sub": None,
        "templates": ["joker", "fine", "disastergirl"],
        "meme_top": "noooo don't cancel",
        "meme_bottom": "i did not want to go anyway",
    },
    {
        "hook": "me replying 'sounds good!'\nto something i\ndidn't read at all 😊",
        "sub": None,
        "templates": ["rollsafe", "interesting", "fry"],
        "meme_top": "read the full message",
        "meme_bottom": "sounds good!",
    },
    {
        "hook": "my brain during\na presentation:\nvs in the shower: 🚿",
        "sub": None,
        "templates": ["drake", "gru", "buzz"],
        "meme_top": "presentation brain: uh um sorry",
        "meme_bottom": "shower brain: and furthermore",
    },
    {
        "hook": "leaving a voicemail\nin 2025 💀",
        "sub": "why would you do this to me",
        "templates": ["mordor", "facepalm", "interesting"],
        "meme_top": "one does not simply",
        "meme_bottom": "leave a voicemail in 2025",
    },
    {
        "hook": "me: i'll text back\nlater\n'later': 3 weeks 📱",
        "sub": None,
        "templates": ["fine", "gru", "joker"],
        "meme_top": "sorry just saw this",
        "meme_bottom": "it was sent in january",
    },
    # --- money / adulting ---
    {
        "hook": "my bank account\nvs my vibe 💸",
        "sub": None,
        "templates": ["stonks", "drake", "rollsafe"],
        "meme_top": "bank account: -$12",
        "meme_bottom": "my vibe: abundant",
    },
    {
        "hook": "me doing mental math\nat the grocery store\nlike i'm solving physics 🧮",
        "sub": None,
        "templates": ["rollsafe", "interesting", "buzz"],
        "meme_top": "ok so if i put back the avocado",
        "meme_bottom": "i can afford the fancy pasta",
    },
    {
        "hook": "bills came in.\nso we're not\neating out this week 😭",
        "sub": None,
        "templates": ["fine", "gru", "facepalm"],
        "meme_top": "me on the 1st of the month",
        "meme_bottom": "me on the 3rd",
    },
    {
        "hook": "inflation really said\n'enjoy paying $8\nfor a coffee' ☕",
        "sub": "thanks i love trauma",
        "templates": ["joker", "interesting", "mordor"],
        "meme_top": "me in 2019: $4 coffee is expensive",
        "meme_bottom": "me in 2025: only $8? deal",
    },
    # --- work / office ---
    {
        "hook": "every standup ever:\n'no blockers' 🫡",
        "sub": "(blocked on 4 things)",
        "templates": ["rollsafe", "fine", "chosen"],
        "meme_top": "am i blocked",
        "meme_bottom": "if i don't mention it am i blocked",
    },
    {
        "hook": "the 1-hour meeting\nthat could have\nbeen an email 📧",
        "sub": None,
        "templates": ["mordor", "gru", "facepalm"],
        "meme_top": "one does not simply",
        "meme_bottom": "skip the pointless meeting",
    },
    {
        "hook": "remote work be like:\ncamera on 👔\n...from the waist up 🩳",
        "sub": None,
        "templates": ["drake", "rollsafe", "interesting"],
        "meme_top": "professional from waist up",
        "meme_bottom": "pajamas from waist down",
    },
    {
        "hook": "me pretending to\nlook busy when someone\nwalks past my desk 🖥️",
        "sub": None,
        "templates": ["rollsafe", "buzz", "interesting"],
        "meme_top": "alt tabbing to spreadsheet",
        "meme_bottom": "like i was definitely working",
    },
    # --- gen z / internet brain ---
    {
        "hook": "my screen time\nreport showing up\nevery sunday 📊",
        "sub": "i did not consent to this information",
        "templates": ["joker", "facepalm", "disastergirl"],
        "meme_top": "apple: your screen time was 9 hours",
        "meme_bottom": "me: noted *opens tiktok*",
    },
    {
        "hook": "the 'for you page'\nknows me better\nthan i know myself 😰",
        "sub": None,
        "templates": ["fry", "interesting", "buzz"],
        "meme_top": "not sure if im curious about this topic",
        "meme_bottom": "or if tiktok made me curious",
    },
    {
        "hook": "youtube: skip ads\nalso youtube: 3 unskippable ads 😤",
        "sub": None,
        "templates": ["gru", "drake", "joker"],
        "meme_top": "skip ads after 5 seconds",
        "meme_bottom": "no",
    },
    {
        "hook": "my attention span:\n2019 vs now 🧠",
        "sub": "anyway back to scrolling",
        "templates": ["stonks", "drake", "rollsafe"],
        "meme_top": "2019: could watch 2 hour movie",
        "meme_bottom": "2025: 30 second video too long",
    },
    # --- food / relatable life ---
    {
        "hook": "cooking at home\nvs ordering delivery:\nthe internal debate 🍕",
        "sub": None,
        "templates": ["drake", "gru", "exit"],
        "meme_top": "cook healthy meal at home",
        "meme_bottom": "uber eats said the word",
    },
    {
        "hook": "me saying 'i'll meal prep\nthis sunday' since 2019 🥗",
        "sub": None,
        "templates": ["rollsafe", "interesting", "chosen"],
        "meme_top": "this sunday will be different",
        "meme_bottom": "this sunday:",
    },
    {
        "hook": "the microwave beeping\nand me not getting up\nfor 20 minutes 😶",
        "sub": None,
        "templates": ["fine", "joker", "fry"],
        "meme_top": "microwave: food is ready",
        "meme_bottom": "me: it'll keep",
    },
    # --- relationships / social ---
    {
        "hook": "me explaining my\ncareer to my family\nat thanksgiving 🦃",
        "sub": "so you make websites?",
        "templates": ["mordor", "facepalm", "rollsafe"],
        "meme_top": "one does not simply",
        "meme_bottom": "explain software engineering at dinner",
    },
    {
        "hook": "sending a text\nthen immediately going\non do not disturb 💬",
        "sub": None,
        "templates": ["disastergirl", "joker", "fine"],
        "meme_top": "send risky text",
        "meme_bottom": "immediately become unavailable",
    },
    {
        "hook": "my linkedin: thriving 💼\nmy actual situation: 😮‍💨",
        "sub": None,
        "templates": ["drake", "rollsafe", "stonks"],
        "meme_top": "linkedin me: excited to announce",
        "meme_bottom": "real me:",
    },
    # --- bonus bangers ---
    {
        "hook": "imposter syndrome hits\ndifferent when you\nactually wrote the code 🫠",
        "sub": None,
        "templates": ["rollsafe", "fry", "interesting"],
        "meme_top": "did i write this code",
        "meme_bottom": "or did i just manifest it",
    },
    {
        "hook": "the confidence i have\ndoing something wrong\nvery quickly 💪",
        "sub": None,
        "templates": ["rollsafe", "chosen", "interesting"],
        "meme_top": "i have no idea what im doing",
        "meme_bottom": "but im doing it fast",
    },
    {
        "hook": "autocorrect changing\n'on my way'\nto 'on my day' 📱",
        "sub": "sent it anyway",
        "templates": ["facepalm", "joker", "fine"],
        "meme_top": "autocorrect: i got you",
        "meme_bottom": "autocorrect:",
    },
]


def fetch_meme(template: str, top: str, bottom: str) -> bytes | None:
    """Fetch meme from memegen.link."""
    import requests

    def _clean(t: str) -> str:
        return t.replace(" ", "_").replace("?", "~q").replace("#", "~h").replace("/", "~s")

    url = f"https://api.memegen.link/images/{template}/{_clean(top)}/{_clean(bottom)}.png?width=1080"
    try:
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        return r.content
    except Exception as e:
        logger.warning("memegen fetch failed for %s: %s", template, e)
        return None


def get_music() -> str | None:
    """Pick a random track from audio_library."""
    lib = Path("audio_library")
    if not lib.is_dir():
        return None
    tracks = list(lib.glob("*.mp3")) + list(lib.glob("*.wav"))
    if not tracks:
        return None
    return str(random.choice(tracks))


def generate_viral_meme_reel(output_path: str, duration: float = 9) -> tuple[str, str]:
    """Generate one viral meme reel. Returns (video_path, caption)."""
    from video import compose_reel
    from transitions import fade_out

    hook = random.choice(VIRAL_HOOKS)
    template = random.choice(hook["templates"])

    # Get meme image
    logger.info("Fetching meme: %s", template)
    meme_bytes = fetch_meme(template, hook["meme_top"], hook["meme_bottom"])

    reel_data = {
        "hook_text": hook["hook"],
        "sub_text": hook.get("sub"),
        "meme_template": template,
        "meme_top": hook["meme_top"],
        "meme_bottom": hook["meme_bottom"],
        "format": "meme",
        "bot_name": "",
    }

    logger.info("Rendering reel...")
    video = compose_reel(
        reel_data,
        meme_image_bytes=meme_bytes,
        duration=duration,
        fps=30,
        is_memegen=True,
        show_cta=False,
    )

    # Add music
    music_path = get_music()
    if music_path:
        from moviepy import AudioFileClip, CompositeAudioClip
        try:
            music = AudioFileClip(music_path).subclipped(0, duration)
            music = music.with_volume_scaled(0.18)  # subtle bed under silent video
            if video.audio:
                audio = CompositeAudioClip([video.audio, music])
            else:
                audio = music
            video = video.with_audio(audio)
            logger.info("Added music: %s", Path(music_path).name)
        except Exception as e:
            logger.warning("Music failed: %s", e)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    video.write_videofile(
        output_path, fps=30, codec="libx264",
        audio_codec="aac", preset="medium", logger=None,
    )
    video.close()

    # Simple caption
    hook_text = hook["hook"].replace("\n", " ").strip()
    caption = f'{hook_text}\n\n#relatable #memes #fyp #foryoupage'
    return output_path, caption


def main():
    parser = argparse.ArgumentParser(description="Viral relatable meme reels — no branding")
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--output", default="./output/")
    parser.add_argument("--duration", type=float, default=9)
    parser.add_argument(
        "--telegram-token", default=os.getenv("TELEGRAM_BOT_TOKEN"),
    )
    parser.add_argument(
        "--telegram-chat-id", default=os.getenv("TELEGRAM_CHAT_ID"),
    )
    args = parser.parse_args()

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"🎬 Viral Meme Reels — generating {args.count} reel(s)")
    print("─" * 40)

    for i in range(1, args.count + 1):
        filename = f"viral_meme_{i:03d}.mp4"
        video_path = str(out_dir / filename)
        caption_path = str(out_dir / f"viral_meme_{i:03d}.txt")

        print(f"\n[{i}/{args.count}] Generating...", end=" ", flush=True)
        try:
            path, caption = generate_viral_meme_reel(video_path, args.duration)
            size_kb = Path(path).stat().st_size / 1024
            print(f"✓ ({size_kb:.0f}KB)")
        except Exception as e:
            print(f"✗ ({e})")
            continue

        Path(caption_path).write_text(caption, encoding="utf-8")

        if args.telegram_token and args.telegram_chat_id:
            from telegram import send_document
            print(f"  → Sending to Telegram...", end=" ", flush=True)
            ok = send_document(args.telegram_token, args.telegram_chat_id, path, caption)
            print("✓" if ok else "✗")

    print(f"\n✅ Done! Output in {out_dir}/")


if __name__ == "__main__":
    main()
