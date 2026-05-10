"""Animated viral format composers for Devexana Reel Generator.

Creates moviepy compositions with frame-by-frame animation:
- iMessage: bubbles appear one by one with typing indicators
- Reddit: scrolling through a WSB thread
- Notification: slides in from top like a real iOS notification
"""

import os
import random

import numpy as np
from moviepy import AudioFileClip, ColorClip, CompositeVideoClip, ImageClip
from moviepy import concatenate_audioclips
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

import io as _io

from config import VIDEO_WIDTH, VIDEO_HEIGHT, BG_COLOR, GREEN_PROFIT, PURPLE_ACCENT
from images import _find_font, _get_logo, _center_text, create_hook_card, create_cta_image, load_and_resize_image


def _load_screenshot(screenshot_bytes: bytes) -> Image.Image:
    """Load a Playwright screenshot directly — no cropping, no resizing."""
    return Image.open(_io.BytesIO(screenshot_bytes)).convert("RGBA")
from transitions import fade_in, fade_out, slide_up
from viral_formats import get_random_reddit_post
from simulators import render_imessage_frames, render_reddit_screenshot


def _pil_to_clip(pil_img, duration: float, start: float = 0):
    arr = np.array(pil_img)
    clip = ImageClip(arr, transparent=True)
    return clip.with_duration(duration).with_start(start)


# ===========================
# IMESSAGE ANIMATED REEL
# ===========================

def _render_bubble(text: str, side: str, width: int = 700) -> Image.Image:
    """Render a single iMessage bubble."""
    font = _find_font(26, bold=False)
    temp = Image.new("RGBA", (1, 1))
    td = ImageDraw.Draw(temp)
    bbox = td.textbbox((0, 0), text, font=font)
    text_w = min(bbox[2] - bbox[0], width - 40)
    text_h = bbox[3] - bbox[1]
    bw = text_w + 40
    bh = text_h + 28

    # Full-width image so positioning is consistent
    img = Image.new("RGBA", (VIDEO_WIDTH, bh + 8), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    if side == "blue":
        bx = VIDEO_WIDTH - bw - 30
        fill = (0, 122, 255, 255)
        text_color = (255, 255, 255, 255)
    else:
        bx = 30
        fill = (55, 52, 68, 255)
        text_color = (235, 233, 245, 255)

    draw.rounded_rectangle([(bx, 4), (bx + bw, 4 + bh)], radius=20, fill=fill)
    draw.text((bx + 20, 4 + 12), text, fill=text_color, font=font)
    return img


def _render_typing_indicator() -> Image.Image:
    """Render the '...' typing indicator bubble."""
    img = Image.new("RGBA", (VIDEO_WIDTH, 50), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([(30, 4), (110, 44)], radius=20, fill=(55, 52, 68, 255))
    # Three dots
    for i, x in enumerate([52, 65, 78]):
        gray = 140 + i * 20
        draw.ellipse([(x, 18), (x + 10, 28)], fill=(gray, gray, gray + 10, 255))
    return img


_OLD_CONVO_TEMPLATES = [
    [
        ("gray", "bro stop wasting money on prediction markets"),
        ("gray", "that's literally gambling"),
        ("blue", "I let AI handle it"),
        ("gray", "lmaooo ok"),
        ("blue", "+${pnl} on \"{market}\""),
        ("gray", "wait how"),
        ("blue", "{bot}. built in 30 seconds."),
        ("gray", "send link rn"),
    ],
    [
        ("gray", "what do you even do for money"),
        ("blue", "I built an AI bot"),
        ("gray", "that's not a real job"),
        ("blue", "it made +${pnl} this week"),
        ("gray", "..."),
        ("gray", "what bot"),
        ("blue", "{bot} on devexana"),
        ("gray", "can you build me one"),
    ],
    [
        ("gray", "you still trading manually?"),
        ("blue", "nah I let AI do it now"),
        ("gray", "AI can't trade lol"),
        ("blue", "[screenshot of +${pnl}]"),
        ("gray", "BRO"),
        ("gray", "HOW"),
        ("blue", "devexana.com"),
        ("blue", "you're welcome"),
    ],
    [
        ("blue", "guess what"),
        ("gray", "what"),
        ("blue", "my bot just hit +${pnl}"),
        ("gray", "cap"),
        ("blue", "on \"{market}\""),
        ("gray", "while you were doing what"),
        ("blue", "sleeping lmao"),
        ("gray", "I need this immediately"),
    ],
]


def _render_pil_imessage(bot_name: str, market: str, pnl: int, contact: str) -> Image.Image:
    """Render an iMessage conversation using PIL (no Playwright dependency)."""
    from simulators import CONVO_TEMPLATES
    template = random.choice(CONVO_TEMPLATES)

    messages = []
    for side, text in template:
        text = text.replace("{pnl}", f"{pnl:,}")
        text = text.replace("{market}", market)
        text = text.replace("{bot}", bot_name)
        messages.append((side, text))

    # Render full conversation image
    header_h = 180
    total_h = header_h
    bubbles = []
    for side, text in messages:
        b = _render_bubble(text, side)
        bubbles.append(b)
        total_h += b.height

    total_h = min(total_h + 60, VIDEO_HEIGHT)
    img = Image.new("RGBA", (VIDEO_WIDTH, total_h), (0, 0, 0, 255))
    draw = ImageDraw.Draw(img)

    # Status bar
    font_status = _find_font(19, bold=True)
    font_contact = _find_font(22, bold=True)
    font_sub = _find_font(14, bold=False)

    draw.text((30, 14), "9:41", fill=(255, 255, 255, 255), font=font_status)
    draw.text((VIDEO_WIDTH - 130, 14), "5G  100%", fill=(255, 255, 255, 255), font=font_sub)

    # Avatar circle
    cx = VIDEO_WIDTH // 2
    draw.ellipse([(cx - 22, 50), (cx + 22, 94)], fill=(88, 86, 214, 255))
    avatar_font = _find_font(20, bold=True)
    draw.text((cx - 8, 60), contact[0].upper(), fill=(255, 255, 255, 255), font=avatar_font)

    # Contact name
    name_x = _center_text(draw, contact, font_contact, VIDEO_WIDTH)
    draw.text((name_x, 100), contact, fill=(255, 255, 255, 255), font=font_contact)
    imsg_x = _center_text(draw, "iMessage", font_sub, VIDEO_WIDTH)
    draw.text((imsg_x, 128), "iMessage", fill=(142, 142, 147, 255), font=font_sub)

    # Divider
    draw.line([(20, 155), (VIDEO_WIDTH - 20, 155)], fill=(56, 56, 58, 255), width=1)

    # Timestamp
    ts_x = _center_text(draw, "Today 9:38 PM", font_sub, VIDEO_WIDTH)
    draw.text((ts_x, 162), "Today 9:38 PM", fill=(142, 142, 147, 255), font=font_sub)

    # Paste bubbles
    y = header_h
    for b in bubbles:
        if y + b.height > total_h - 10:
            break
        img.paste(b, (0, y), b)
        y += b.height

    return img


def compose_imessage_reel(reel_data: dict, duration: float = 10, fps: int = 30) -> CompositeVideoClip:
    """Compose an iMessage reel — conversation fills the screen.

    Tries Playwright first for pixel-perfect iOS rendering.
    Falls back to PIL-based rendering if Playwright fails.
    """
    clips = []
    bot_name = reel_data.get("bot_name", "Bot")
    market = reel_data.get("market", "Fed Rate Decision")
    pnl = reel_data.get("total_pnl", 5000)

    # Background
    bg = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=BG_COLOR)
    bg = bg.with_duration(duration)
    clips.append(bg)

    # Try Playwright first
    frames = render_imessage_frames(bot_name, market, pnl)
    screenshot_ok = False

    if frames:
        final_screenshot = _load_screenshot(frames[-1])
        # Only use if it actually has message content (height > 400px)
        if final_screenshot.height > 400:
            img_y = max(0, (VIDEO_HEIGHT - final_screenshot.height) // 2)
            img_clip = _pil_to_clip(final_screenshot, duration=duration, start=0)
            img_clip = img_clip.with_position((0, img_y))
            clips.append(img_clip)
            screenshot_ok = True

    # PIL fallback if Playwright failed or produced empty output
    if not screenshot_ok:
        contact = random.choice(["Babe", "Your Ex", "Mom", "Gym Bro", "Coworker", "Best Friend", "Roommate"])
        pil_img = _render_pil_imessage(bot_name, market, pnl, contact)
        img_y = max(0, (VIDEO_HEIGHT - pil_img.height) // 2)
        img_clip = _pil_to_clip(pil_img, duration=duration, start=0)
        img_clip = img_clip.with_position((0, img_y))
        clips.append(img_clip)

    # CTA overlays at very bottom
    cta_img = create_cta_image()
    cta_clip = _pil_to_clip(cta_img, duration=duration - 1.5, start=1.5)
    cta_clip = cta_clip.with_position(((VIDEO_WIDTH - cta_img.width) // 2, VIDEO_HEIGHT - 220))
    cta_clip = fade_in(cta_clip, duration=0.4)
    clips.append(cta_clip)

    # Add bloop sounds staggered across the duration
    audio_clips = []
    bloop_path = os.path.join(ASSETS_DIR, "bloop.wav")
    receive_path = os.path.join(ASSETS_DIR, "receive.wav")
    num_msgs = len(frames) if frames else 8
    for idx in range(num_msgs):
        sound_time = 0.3 + idx * (duration - 2) / num_msgs
        if sound_time >= duration - 1:
            break
        sound_file = bloop_path if idx % 2 == 0 else receive_path
        if os.path.exists(sound_file):
            try:
                snd = AudioFileClip(sound_file).with_start(sound_time)
                audio_clips.append(snd)
            except Exception:
                pass

    final = CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT))
    final = final.with_duration(duration)

    if audio_clips:
        from moviepy import CompositeAudioClip
        combined_audio = CompositeAudioClip(audio_clips).with_duration(duration)
        final = final.with_audio(combined_audio)

    final = fade_out(final, duration=0.5)
    return final


# ===========================
# REDDIT SCROLLING REEL
# ===========================

def _render_reddit_frame(post: dict, width: int = VIDEO_WIDTH - 40) -> Image.Image:
    """Render a full Reddit post — dark mode, proper spacing, readable."""
    font_sub = _find_font(22, bold=True)
    font_user = _find_font(18, bold=False)
    font_title = _find_font(34, bold=True)
    font_body = _find_font(24, bold=False)
    font_meta = _find_font(20, bold=True)

    title = post["title"]
    body = post["body"]

    def wrap(text, max_chars):
        lines = []
        for paragraph in text.split("\n"):
            words = paragraph.split()
            current = ""
            for w in words:
                if len(current + " " + w) > max_chars and current:
                    lines.append(current)
                    current = w
                else:
                    current = (current + " " + w).strip()
            if current:
                lines.append(current)
            if not paragraph.strip():
                lines.append("")
        return lines

    title_lines = wrap(title, 28)
    body_lines = wrap(body, 36)

    total_h = 100 + len(title_lines) * 46 + 30 + len(body_lines) * 34 + 100
    img = Image.new("RGBA", (width, total_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Card background — proper Reddit dark mode
    draw.rounded_rectangle([(0, 0), (width - 1, total_h - 1)], radius=16, fill=(26, 26, 27, 255))

    # Left upvote bar
    upvotes = post.get("upvotes", 4200)
    draw.rounded_rectangle([(0, 0), (6, total_h - 1)], radius=3, fill=(255, 100, 50, 255))

    y = 24
    pad = 28

    # Subreddit
    draw.text((pad, y), post.get("subreddit", "r/wallstreetbets"), fill=(75, 135, 255, 255), font=font_sub)
    y += 30

    # Username + time + awards
    draw.text((pad, y), f"u/{post.get('username', 'anon')} \u00b7 2h", fill=(130, 130, 135, 255), font=font_user)
    y += 40

    # Title — bigger, bolder
    for line in title_lines:
        draw.text((pad, y), line, fill=(245, 245, 250, 255), font=font_title)
        y += 46
    y += 20

    # Divider line
    draw.line([(pad, y), (width - pad, y)], fill=(50, 50, 55, 255), width=1)
    y += 20

    # Body text
    for line in body_lines:
        if line == "":
            y += 12
            continue
        draw.text((pad, y), line, fill=(200, 200, 210, 255), font=font_body)
        y += 34
    y += 30

    # Bottom bar — upvotes, comments, share
    draw.text((pad, y), f"\u2b06 {upvotes:,}", fill=(255, 100, 50, 255), font=font_meta)
    draw.text((pad + 120, y), "\u2b07", fill=(140, 140, 145, 255), font=font_meta)
    draw.text((pad + 180, y), f"\U0001f4ac 847 comments", fill=(140, 140, 145, 255), font=font_meta)
    draw.text((pad + 430, y), "\U0001f3c6 42", fill=(255, 200, 50, 255), font=font_meta)

    return img


def compose_reddit_reel(reel_data: dict, duration: float = 10, fps: int = 30) -> CompositeVideoClip:
    """Compose a Reddit reel with hook card at top + 3 stacked posts below."""
    clips = []

    # Get 3 different Reddit posts
    posts = [get_random_reddit_post() for _ in range(3)]

    # Render all 3 as one tall screenshot via Playwright
    reddit_bytes = render_reddit_screenshot(posts)

    # Background
    bg = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=(3, 3, 3))
    bg = bg.with_duration(duration)
    clips.append(bg)

    # Hook card at top — same as other formats for brand consistency
    hook_img = create_hook_card(reel_data["hook_text"], reel_data.get("sub_text"))
    hook_clip = _pil_to_clip(hook_img, duration=duration, start=0)
    hook_clip = hook_clip.with_position((0, 0))
    clips.append(hook_clip)

    hook_bottom = hook_img.height

    if reddit_bytes:
        reddit_pil = _load_screenshot(reddit_bytes)

        # Resize to fit below hook card and above CTA
        available_h = VIDEO_HEIGHT - hook_bottom - 280
        if reddit_pil.height > available_h:
            ratio = available_h / reddit_pil.height
            new_w = int(reddit_pil.width * ratio)
            new_h = int(reddit_pil.height * ratio)
            reddit_pil = reddit_pil.resize((new_w, new_h), Image.LANCZOS)

        reddit_clip = _pil_to_clip(reddit_pil, duration=duration - 0.5, start=0.5)
        reddit_clip = reddit_clip.with_position((0, hook_bottom))
        reddit_clip = fade_in(reddit_clip, duration=0.4)
        clips.append(reddit_clip)

    # CTA overlays at bottom
    cta_img = create_cta_image()
    cta_clip = _pil_to_clip(cta_img, duration=duration - 1.5, start=1.5)
    cta_clip = cta_clip.with_position(((VIDEO_WIDTH - cta_img.width) // 2, VIDEO_HEIGHT - 280))
    cta_clip = fade_in(cta_clip, duration=0.4)
    clips.append(cta_clip)

    # Add reel data for caption
    reel_data["clip_title"] = f"Reddit: {posts[0]['title'][:40]}"

    final = CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT))
    final = final.with_duration(duration)
    final = fade_out(final, duration=0.5)
    return final


# ===========================
# NOTIFICATION SLIDE-IN REEL
# ===========================

def _render_notification(bot_name: str, market: str, pnl: int, win_rate: float) -> Image.Image:
    """Render an iOS-style notification card."""
    width = VIDEO_WIDTH - 40
    height = 180
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Frosted glass card
    draw.rounded_rectangle([(0, 0), (width - 1, height - 1)], radius=28, fill=(48, 45, 58, 245))

    font_app = _find_font(18, bold=True)
    font_title = _find_font(24, bold=True)
    font_body = _find_font(21, bold=False)
    font_time = _find_font(16, bold=False)

    # App icon
    logo = _get_logo(38)
    img.paste(logo, (18, 18), logo)

    # App name + time
    draw.text((66, 18), "Devexana", fill=(185, 185, 195, 255), font=font_app)
    draw.text((width - 60, 18), "now", fill=(130, 130, 140, 255), font=font_time)

    # Title
    draw.text((66, 50), f"\U0001f4b0 {bot_name} closed a trade", fill=(255, 255, 255, 255), font=font_title)

    # Profit line
    draw.text((66, 84), f"+${pnl:,} on \"{market}\"", fill=GREEN_PROFIT + (255,), font=font_body)

    # Subtitle
    draw.text((66, 116), f"{win_rate}% win rate \u00b7 Tap to view \u203a", fill=(160, 155, 175, 255), font=font_body)

    # iOS home indicator
    pill_w = 140
    pill_x = (width - pill_w) // 2
    draw.rounded_rectangle([(pill_x, height - 20), (pill_x + pill_w, height - 14)], radius=3, fill=(80, 75, 95, 200))

    return img


def compose_notification_reel(reel_data: dict, duration: float = 8, fps: int = 30) -> CompositeVideoClip:
    """Compose a notification reel — notification slides in from top, lingers, then CTA."""
    clips = []

    # Dark background (simulating lock screen)
    bg = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=BG_COLOR)
    bg = bg.with_duration(duration)
    clips.append(bg)

    # Hook card at top
    hook_img = create_hook_card(reel_data["hook_text"], reel_data.get("sub_text"))
    hook_clip = _pil_to_clip(hook_img, duration=duration, start=0)
    hook_clip = hook_clip.with_position((0, 0))
    clips.append(hook_clip)

    # Notification 1 — fade in at 1.2s
    notif_img = _render_notification(
        reel_data["bot_name"], reel_data["market"],
        reel_data["total_pnl"], reel_data["win_rate"],
    )
    notif_x = (VIDEO_WIDTH - notif_img.width) // 2
    notif_y = hook_img.height + 80

    notif_clip = _pil_to_clip(notif_img, duration=duration - 1.2, start=1.2)
    notif_clip = notif_clip.with_position((notif_x, notif_y))
    notif_clip = fade_in(notif_clip, duration=0.4)
    clips.append(notif_clip)

    # Notification 2 — fade in at 3.0s (another trade)
    pnl2 = random.randint(200, 3000)
    notif2_markets = ["Bitcoin $100K", "Fed Rate Cut", "Egg Prices April",
                      "S&P 500 ATH", "March Madness Champion", "CPI Print Under 3%"]
    notif2_img = _render_notification(
        reel_data["bot_name"],
        random.choice(notif2_markets),
        pnl2, reel_data["win_rate"],
    )
    notif2_y = notif_y + notif_img.height + 20
    notif2_clip = _pil_to_clip(notif2_img, duration=duration - 3.0, start=3.0)
    notif2_clip = notif2_clip.with_position((notif_x, notif2_y))
    notif2_clip = fade_in(notif2_clip, duration=0.4)
    clips.append(notif2_clip)

    # Notification 3 — fade in at 4.5s (third trade)
    pnl3 = random.randint(100, 1500)
    notif3_markets = ["NBA MVP 2026", "Government Shutdown April", "Recession by Q4 2026",
                      "NFL Draft Pick #1", "Hurricane Florida August"]
    notif3_img = _render_notification(
        reel_data["bot_name"],
        random.choice(notif3_markets),
        pnl3, reel_data["win_rate"],
    )
    notif3_y = notif2_y + notif2_img.height + 20
    notif3_clip = _pil_to_clip(notif3_img, duration=duration - 4.5, start=4.5)
    notif3_clip = notif3_clip.with_position((notif_x, notif3_y))
    notif3_clip = fade_in(notif3_clip, duration=0.4)
    clips.append(notif3_clip)

    # CTA
    cta_img = create_cta_image()
    cta_start = max(1.5, duration - 2.5)
    cta_clip = _pil_to_clip(cta_img, duration=duration - cta_start, start=cta_start)
    cta_clip = cta_clip.with_position(((VIDEO_WIDTH - cta_img.width) // 2, VIDEO_HEIGHT - 300))
    cta_clip = fade_in(cta_clip, duration=0.4)
    clips.append(cta_clip)

    final = CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT))
    final = final.with_duration(duration)
    final = fade_out(final, duration=0.5)
    return final
