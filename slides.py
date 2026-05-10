"""Static slideshow card generator for Instagram photo Reels.

Generates sets of 1080x1920 PNG images that you upload directly
to Instagram's native photo slideshow Reel feature. You pick the
music and timing in-app.

Formats:
  - stat_reveal: One big stat per slide (win rate, trades, P&L, etc.)
  - day_tracker: "DAY X" dashboard card with multiple metrics
  - hot_take: Orange banner + bold opinion
  - this_or_that: Split-screen A vs B comparison
  - before_after: Before (red/muted) vs After (green/vibrant) slides
  - listicle: Numbered list, one point per slide
  - pov: Moody "POV:" text card
  - things: Minimal "things that just make sense" aesthetic

Usage:
    python slides.py --format stat_reveal --output ./slides/
    python slides.py --format all --output ./slides/ --send
"""

import argparse
import io
import logging
import os
import random
from pathlib import Path
from typing import Optional

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from dotenv import load_dotenv

load_dotenv()

from images import _find_font, _get_logo

logger = logging.getLogger(__name__)

WIDTH = 1080
HEIGHT = 1920

PEXELS_KEY = os.getenv("PEXELS_API_KEY", "")

# Cache fetched background images to avoid repeated API calls
_bg_cache: list[Image.Image] = []

# === COLORS ===
BG = (10, 10, 10)
BG_CARD = (26, 26, 26)
TEXT_PRIMARY = (255, 255, 255)
TEXT_SECONDARY = (136, 136, 136)
TEXT_MUTED = (85, 85, 85)
ACCENT_GREEN = (0, 255, 136)
ACCENT_RED = (255, 68, 68)
ACCENT_ORANGE = (255, 107, 53)
ACCENT_GOLD = (255, 215, 0)
ACCENT_CYAN = (0, 212, 255)
ACCENT_PURPLE = (167, 139, 250)
BORDER = (51, 51, 51)

LOGO_PATH = os.path.join(os.path.dirname(__file__), "devlogo.png")

BG_QUERIES = [
    "dark city skyline night", "trading floor monitors", "dark luxury car interior",
    "dark office computer screens", "city lights bokeh night", "dark abstract technology",
    "wall street night", "dark money bills", "dark laptop code screen",
]


def _fetch_bg_photo() -> Optional[Image.Image]:
    """Fetch a moody stock photo from Pexels, darken and blur it for use as slide background."""
    global _bg_cache
    if _bg_cache:
        return random.choice(_bg_cache).copy()

    if not PEXELS_KEY:
        return None

    query = random.choice(BG_QUERIES)
    try:
        resp = requests.get(
            "https://api.pexels.com/v1/search",
            headers={"Authorization": PEXELS_KEY},
            params={"query": query, "per_page": 15, "orientation": "portrait", "size": "medium"},
            timeout=15,
        )
        resp.raise_for_status()
        photos = resp.json().get("photos", [])
        if not photos:
            return None

        # Download 3-5 photos and cache them
        for photo in random.sample(photos, min(5, len(photos))):
            src = photo.get("src", {}).get("large2x") or photo.get("src", {}).get("large")
            if not src:
                continue
            try:
                img_resp = requests.get(src, timeout=15)
                img_resp.raise_for_status()
                img = Image.open(io.BytesIO(img_resp.content)).convert("RGB")
                # Resize to cover 1080x1920
                img_ratio = img.width / img.height
                target_ratio = WIDTH / HEIGHT
                if img_ratio > target_ratio:
                    new_h = HEIGHT
                    new_w = int(HEIGHT * img_ratio)
                else:
                    new_w = WIDTH
                    new_h = int(WIDTH / img_ratio)
                img = img.resize((new_w, new_h), Image.LANCZOS)
                # Center crop
                left = (new_w - WIDTH) // 2
                top = (new_h - HEIGHT) // 2
                img = img.crop((left, top, left + WIDTH, top + HEIGHT))
                # Darken + desaturate + blur for moody bg
                arr = np.array(img, dtype=np.float32)
                arr = arr * 0.25  # darken significantly
                gray = np.mean(arr, axis=2, keepdims=True)
                arr = arr * 0.4 + gray * 0.6  # desaturate
                img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
                img = img.filter(ImageFilter.GaussianBlur(radius=3))
                _bg_cache.append(img)
            except Exception:
                continue

        if _bg_cache:
            return random.choice(_bg_cache).copy()
    except Exception as e:
        logger.warning("Pexels fetch failed: %s", e)

    return None


def _new_card(gradient: bool = True, use_photo: bool = True) -> Image.Image:
    """Create a 1080x1920 card with moody photo background or dark gradient."""
    # Try Pexels photo background first
    if use_photo:
        bg = _fetch_bg_photo()
        if bg:
            return bg

    # Fallback to gradient
    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    if gradient:
        arr = np.array(img)
        cy, cx = HEIGHT // 2, WIDTH // 2
        y_grid, x_grid = np.ogrid[:HEIGHT, :WIDTH]
        dist = np.sqrt((x_grid - cx) ** 2 + (y_grid - cy) ** 2)
        max_dist = np.sqrt(cx ** 2 + cy ** 2)
        boost = (15 * (1 - dist / max_dist)).astype(np.uint8)
        arr[:, :, :] = np.clip(arr[:, :, :].astype(np.int16) + boost[:, :, np.newaxis], 0, 255).astype(np.uint8)
        img = Image.fromarray(arr)
    return img


def _add_accent_line(draw: ImageDraw.Draw, y: int, color: tuple = ACCENT_GREEN,
                     width_px: int = 200, thickness: int = 3) -> None:
    """Draw a centered accent line for visual energy."""
    x1 = (WIDTH - width_px) // 2
    x2 = x1 + width_px
    draw.line([(x1, y), (x2, y)], fill=color, width=thickness)


def _add_watermark(img: Image.Image, opacity: float = 0.3) -> None:
    """Add small Devexana logo watermark at bottom center."""
    try:
        logo = _get_logo(40)
        # Position at bottom center
        x = (WIDTH - logo.width) // 2
        y = HEIGHT - 80
        if logo.mode == "RGBA":
            img.paste(logo, (x, y), logo)
        else:
            img.paste(logo, (x, y))
    except Exception:
        pass


def _add_noise(img: Image.Image, intensity: int = 8) -> None:
    """Add subtle film grain noise to an image."""
    import numpy as np
    arr = np.array(img)
    noise = np.random.randint(-intensity, intensity + 1, arr.shape, dtype=np.int16)
    arr = np.clip(arr.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    img.paste(Image.fromarray(arr))


def _center_text(draw: ImageDraw.Draw, text: str, y: int, font: ImageFont.FreeTypeFont,
                 fill=(255, 255, 255), max_width: int = 900) -> int:
    """Draw centered, word-wrapped text. Returns the y position after text."""
    words = text.split()
    lines = []
    current_line = ""
    for word in words:
        test = f"{current_line} {word}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] > max_width and current_line:
            lines.append(current_line)
            current_line = word
        else:
            current_line = test
    if current_line:
        lines.append(current_line)

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (WIDTH - tw) // 2
        # Text shadow for readability on photo backgrounds
        shadow_color = (0, 0, 0)
        for dx, dy in [(2, 2), (-1, -1), (2, 0), (0, 2)]:
            draw.text((x + dx, y + dy), line, font=font, fill=shadow_color)
        draw.text((x, y), line, font=font, fill=fill)
        y += th + 12
    return y


def _draw_pill(draw: ImageDraw.Draw, text: str, center_x: int, y: int,
               bg_color: tuple, text_color: tuple = (0, 0, 0),
               font_size: int = 32) -> None:
    """Draw a colored pill/badge with text."""
    font = _find_font(font_size, bold=True)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pad_x, pad_y = 30, 12
    x1 = center_x - tw // 2 - pad_x
    y1 = y
    x2 = center_x + tw // 2 + pad_x
    y2 = y + th + pad_y * 2
    draw.rounded_rectangle([(x1, y1), (x2, y2)], radius=25, fill=bg_color)
    draw.text((center_x - tw // 2, y + pad_y), text, font=font, fill=text_color)


# =============================================
# SLIDE GENERATORS
# =============================================

def generate_stat_reveal(data: Optional[dict] = None) -> list[Image.Image]:
    """Generate stat reveal cards — one big number per slide."""
    if not data:
        win_rate = round(random.uniform(75, 88), 1)
        total_trades = random.randint(80, 450)
        best_trade = random.randint(1200, 6000)
        net_pnl = random.randint(2500, 9000)
        data = {
            "title": "my bot's stats\nthis month",
            "stats": [
                {"value": f"{win_rate}%", "label": "win rate on prediction markets"},
                {"value": f"{total_trades}", "label": "trades executed automatically"},
                {"value": f"${best_trade:,}", "label": "best single trade"},
                {"value": f"+${net_pnl:,}", "label": "net profit this month"},
            ],
            "cta": "build yours → link in bio",
        }

    slides = []

    # Title slide
    img = _new_card()
    draw = ImageDraw.Draw(img)
    _add_noise(img, 6)
    _add_accent_line(draw, 720, ACCENT_PURPLE, 120, 4)
    font_title = _find_font(56, bold=True)
    _center_text(draw, data["title"], 760, font_title, TEXT_PRIMARY)
    _add_accent_line(draw, 920, ACCENT_PURPLE, 120, 4)
    _add_watermark(img)
    slides.append(img)

    # Stat slides — each one has a glowing accent and label
    stat_colors = [ACCENT_GREEN, ACCENT_CYAN, ACCENT_GOLD, ACCENT_GREEN]
    for idx, stat in enumerate(data["stats"]):
        img = _new_card()
        draw = ImageDraw.Draw(img)
        _add_noise(img, 6)

        color = stat_colors[idx % len(stat_colors)]
        font_value = _find_font(140, bold=True)
        font_label = _find_font(36, bold=False)

        # Accent line above number
        _add_accent_line(draw, 720, color, 80, 4)

        # Big number centered
        bbox = draw.textbbox((0, 0), stat["value"], font=font_value)
        tw = bbox[2] - bbox[0]
        x = (WIDTH - tw) // 2
        draw.text((x, 750), stat["value"], font=font_value, fill=color)

        # Accent line below number
        _add_accent_line(draw, 935, color, 80, 4)

        # Label below
        _center_text(draw, stat["label"], 970, font_label, TEXT_SECONDARY)
        _add_watermark(img)
        slides.append(img)

    # CTA slide
    img = _new_card()
    draw = ImageDraw.Draw(img)
    _add_noise(img, 6)
    font_cta = _find_font(48, bold=True)
    _center_text(draw, data["cta"], 800, font_cta, ACCENT_PURPLE)
    # Larger logo for CTA
    try:
        logo = _get_logo(80)
        img.paste(logo, ((WIDTH - logo.width) // 2, 680), logo)
    except Exception:
        pass
    slides.append(img)

    return slides


def generate_day_tracker(data: Optional[dict] = None) -> list[Image.Image]:
    """Generate a DAY X dashboard tracker card."""
    if not data:
        day = random.randint(12, 90)
        data = {
            "day": day,
            "subtitle": "prediction market bot tracker",
            "metrics": [
                {"value": f"${random.randint(2000, 12000):,}", "label": "Total P&L", "color": ACCENT_GREEN},
                {"value": f"{round(random.uniform(72, 89), 1)}%", "label": "Win Rate", "color": ACCENT_GREEN},
                {"value": f"{random.randint(60, 300)}", "label": "Trades", "color": TEXT_PRIMARY},
                {"value": f"{round(random.uniform(1.5, 3.5), 1)}x", "label": "Avg Return", "color": ACCENT_GREEN},
            ],
            "cta": "follow for daily updates",
        }

    img = _new_card()
    draw = ImageDraw.Draw(img)
    _add_noise(img, 5)

    # DAY X
    font_day = _find_font(96, bold=True)
    day_text = f"DAY {data['day']}"
    bbox = draw.textbbox((0, 0), day_text, font=font_day)
    draw.text(((WIDTH - bbox[2] + bbox[0]) // 2, 350), day_text, font=font_day, fill=TEXT_PRIMARY)

    # Subtitle
    font_sub = _find_font(28, bold=False)
    _center_text(draw, data["subtitle"], 470, font_sub, TEXT_SECONDARY)

    # 2x2 metric grid
    card_w, card_h = 440, 250
    gap = 40
    start_x = (WIDTH - card_w * 2 - gap) // 2
    start_y = 580

    font_val = _find_font(52, bold=True)
    font_lbl = _find_font(24, bold=False)

    for i, metric in enumerate(data["metrics"][:4]):
        col = i % 2
        row = i // 2
        x = start_x + col * (card_w + gap)
        y = start_y + row * (card_h + gap)

        # Card background
        draw.rounded_rectangle([(x, y), (x + card_w, y + card_h)], radius=20, fill=BG_CARD)

        # Value
        color = metric.get("color", TEXT_PRIMARY)
        bbox = draw.textbbox((0, 0), metric["value"], font=font_val)
        vw = bbox[2] - bbox[0]
        draw.text((x + (card_w - vw) // 2, y + 70), metric["value"], font=font_val, fill=color)

        # Label
        bbox = draw.textbbox((0, 0), metric["label"], font=font_lbl)
        lw = bbox[2] - bbox[0]
        draw.text((x + (card_w - lw) // 2, y + 160), metric["label"], font=font_lbl, fill=TEXT_SECONDARY)

    # CTA at bottom
    font_cta = _find_font(30, bold=True)
    _center_text(draw, data["cta"], 1250, font_cta, ACCENT_PURPLE)

    _add_watermark(img)
    return [img]


def generate_hot_take(data: Optional[dict] = None) -> list[Image.Image]:
    """Generate a HOT TAKE opinion card."""
    takes = [
        "Prediction markets will make financial pundits completely irrelevant within 5 years.",
        "If you're still manually trading prediction markets in 2026, you're leaving money on the table.",
        "AI trading bots will outperform 90% of human traders on prediction markets by 2027.",
        "Prediction markets are more accurate than every poll, pundit, and news anchor combined.",
        "The average person should be using prediction markets instead of a savings account.",
        "Sports betting is a casino. Prediction markets are an information market. Know the difference.",
        "In 5 years, not having a trading bot will be like not having a smartphone in 2015.",
    ]

    if not data:
        data = {
            "take": random.choice(takes),
            "subtext": "agree or disagree? drop your take below.",
        }

    img = _new_card()
    draw = ImageDraw.Draw(img)
    _add_noise(img, 6)

    # Orange banner
    _draw_pill(draw, "HOT TAKE", WIDTH // 2, 620, ACCENT_ORANGE, (0, 0, 0), 36)

    # Opinion text
    font_take = _find_font(48, bold=True)
    _center_text(draw, data["take"], 760, font_take, TEXT_PRIMARY, max_width=850)

    # Subtext
    font_sub = _find_font(28, bold=False)
    _center_text(draw, data["subtext"], 1150, font_sub, TEXT_SECONDARY)

    _add_watermark(img)
    return [img]


def generate_this_or_that(data: Optional[dict] = None) -> list[Image.Image]:
    """Generate a This or That comparison card."""
    pairs = [
        ("Bitcoin hits $150K\nby July", "Fed cuts rates\n3 more times"),
        ("Automated bot trading\n24/7", "Manual trading\n8 hours a day"),
        ("$500/month consistent\nfrom bots", "One $5,000 YOLO\non a single contract"),
        ("Prediction markets", "Sports betting"),
        ("Build your own bot\nin 30 seconds", "Copy someone else's\ntrades blindly"),
    ]

    if not data:
        pair = random.choice(pairs)
        data = {"option_a": pair[0], "option_b": pair[1], "title": "WHICH WOULD YOU BET ON?"}

    img = _new_card()
    draw = ImageDraw.Draw(img)

    # Title
    font_title = _find_font(44, bold=True)
    _center_text(draw, data["title"], 350, font_title, TEXT_PRIMARY)

    # Divider line
    mid_y = HEIGHT // 2
    draw.line([(80, mid_y), (WIDTH - 80, mid_y)], fill=BORDER, width=2)

    # VS badge
    _draw_pill(draw, "VS", WIDTH // 2, mid_y - 25, ACCENT_PURPLE, TEXT_PRIMARY, 28)

    # Option A (top half with cyan tint)
    font_opt = _find_font(44, bold=True)
    font_label = _find_font(64, bold=True)

    # A label
    bbox = draw.textbbox((0, 0), "A", font=font_label)
    draw.text(((WIDTH - bbox[2] + bbox[0]) // 2, 520), "A", font=font_label, fill=ACCENT_CYAN)
    _center_text(draw, data["option_a"], 620, font_opt, TEXT_PRIMARY, max_width=800)

    # B label
    bbox = draw.textbbox((0, 0), "B", font=font_label)
    draw.text(((WIDTH - bbox[2] + bbox[0]) // 2, mid_y + 80), "B", font=font_label, fill=ACCENT_RED)
    _center_text(draw, data["option_b"], mid_y + 180, font_opt, TEXT_PRIMARY, max_width=800)

    # CTA
    font_cta = _find_font(28, bold=False)
    _center_text(draw, "comment A or B below", 1500, font_cta, TEXT_SECONDARY)

    _add_watermark(img)
    return [img]


def generate_before_after(data: Optional[dict] = None) -> list[Image.Image]:
    """Generate Before/After comparison slides."""
    if not data:
        data = {
            "before": [
                "Manually checking Kalshi every hour",
                "Missing contracts because you were asleep",
                "Emotional entries based on gut feeling",
                "No risk management strategy",
                "Average returns: you don't even track them",
            ],
            "after": [
                "Bot monitors markets 24/7",
                "Automated entries on your criteria",
                "Data-driven decisions, zero emotion",
                "Position sizing and risk limits built in",
                "Full performance dashboard and tracking",
            ],
        }

    slides = []

    # Before slide
    img = _new_card()
    draw = ImageDraw.Draw(img)
    _add_noise(img, 6)
    _draw_pill(draw, "BEFORE DEVEXANA", WIDTH // 2, 450, ACCENT_RED, TEXT_PRIMARY, 32)
    font_item = _find_font(36, bold=False)
    y = 560
    for item in data["before"]:
        _center_text(draw, f"• {item}", y, font_item, TEXT_MUTED, max_width=850)
        y += 100
    _add_watermark(img)
    slides.append(img)

    # After slide
    img = _new_card()
    draw = ImageDraw.Draw(img)
    _add_noise(img, 6)
    _draw_pill(draw, "AFTER DEVEXANA", WIDTH // 2, 450, ACCENT_GREEN, (0, 0, 0), 32)
    font_item = _find_font(36, bold=False)
    y = 560
    for item in data["after"]:
        _center_text(draw, f"• {item}", y, font_item, TEXT_PRIMARY, max_width=850)
        y += 100
    _add_watermark(img)
    slides.append(img)

    # CTA slide
    img = _new_card()
    draw = ImageDraw.Draw(img)
    _add_noise(img, 6)
    font_cta = _find_font(52, bold=True)
    _center_text(draw, "ready for your AFTER?", 750, font_cta, TEXT_PRIMARY)
    font_sub = _find_font(32, bold=False)
    _center_text(draw, "link in bio", 860, font_sub, ACCENT_PURPLE)
    try:
        logo = _get_logo(80)
        img.paste(logo, ((WIDTH - logo.width) // 2, 630), logo)
    except Exception:
        pass
    slides.append(img)

    return slides


def generate_listicle(data: Optional[dict] = None) -> list[Image.Image]:
    """Generate numbered listicle slides — one point per slide."""
    if not data:
        data = {
            "title": "5 reasons prediction markets\nare replacing sports betting",
            "items": [
                {"title": "You bet on real-world outcomes", "sub": "Elections, weather, economic data — not random games"},
                {"title": "The odds are based on information", "sub": "Not house edges and rigged spreads"},
                {"title": "You can automate your strategy", "sub": "Bots execute 24/7 while you sleep"},
                {"title": "Markets are more efficient", "sub": "Prediction markets outperform polls and pundits"},
                {"title": "It's regulated and legal", "sub": "Kalshi is CFTC-regulated in the US"},
            ],
            "cta": "start automating your trades\nlink in bio",
        }

    slides = []

    # Title slide
    img = _new_card()
    draw = ImageDraw.Draw(img)
    _add_noise(img, 6)
    font_title = _find_font(52, bold=True)
    _center_text(draw, data["title"], 750, font_title, TEXT_PRIMARY)
    _add_watermark(img)
    slides.append(img)

    # Item slides
    for i, item in enumerate(data["items"]):
        img = _new_card()
        draw = ImageDraw.Draw(img)
        _add_noise(img, 6)

        # Big number
        font_num = _find_font(160, bold=True)
        num_text = str(i + 1)
        bbox = draw.textbbox((0, 0), num_text, font=font_num)
        draw.text(((WIDTH - bbox[2] + bbox[0]) // 2, 550), num_text, font=font_num, fill=ACCENT_GREEN)

        # Title
        font_title = _find_font(44, bold=True)
        _center_text(draw, item["title"], 800, font_title, TEXT_PRIMARY, max_width=850)

        # Subtitle
        font_sub = _find_font(30, bold=False)
        _center_text(draw, item["sub"], 920, font_sub, TEXT_SECONDARY, max_width=800)

        # Progress bar
        bar_y = 1300
        bar_w = 600
        bar_h = 6
        bar_x = (WIDTH - bar_w) // 2
        draw.rounded_rectangle([(bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h)],
                               radius=3, fill=BG_CARD)
        fill_w = int(bar_w * (i + 1) / len(data["items"]))
        draw.rounded_rectangle([(bar_x, bar_y), (bar_x + fill_w, bar_y + bar_h)],
                               radius=3, fill=ACCENT_GREEN)

        _add_watermark(img)
        slides.append(img)

    # CTA slide
    img = _new_card()
    draw = ImageDraw.Draw(img)
    _add_noise(img, 6)
    font_cta = _find_font(44, bold=True)
    _center_text(draw, data["cta"], 800, font_cta, ACCENT_PURPLE)
    try:
        logo = _get_logo(80)
        img.paste(logo, ((WIDTH - logo.width) // 2, 670), logo)
    except Exception:
        pass
    slides.append(img)

    return slides


def generate_pov(data: Optional[dict] = None) -> list[Image.Image]:
    """Generate a moody POV text card."""
    povs = [
        "your prediction market bot just closed a 340% return on a weather contract while you were sleeping",
        "you built a trading bot in 30 seconds using plain English and it's already outperforming your manual trades",
        "everyone's arguing about the election and your bot already has money on the outcome",
        "your bot traded the Fed rate decision before CNBC even finished their segment",
        "you check your phone at lunch and your bot made more than your morning shift",
        "your friends are picking March Madness brackets by hand and your bot already locked in 12 contracts",
    ]

    if not data:
        data = {"pov": random.choice(povs)}

    img = _new_card()
    draw = ImageDraw.Draw(img)
    _add_noise(img, 10)

    # POV label
    font_label = _find_font(36, bold=True)
    bbox = draw.textbbox((0, 0), "POV:", font=font_label)
    draw.text(((WIDTH - bbox[2] + bbox[0]) // 2, 650), "POV:", font=font_label, fill=TEXT_SECONDARY)

    # Scenario text
    font_text = _find_font(44, bold=False)
    _center_text(draw, data["pov"], 740, font_text, TEXT_PRIMARY, max_width=850)

    _add_watermark(img, opacity=0.2)
    return [img]


def generate_things(data: Optional[dict] = None) -> list[Image.Image]:
    """Generate 'things that just make sense' minimal cards."""
    if not data:
        data = {
            "items": [
                "letting a bot execute trades while you sleep",
                "betting on outcomes you actually understand",
                "prediction markets over sports betting",
                "systematic risk management on every trade",
                "automating your edge on Kalshi with devexana",
            ],
        }

    slides = []

    # Title slide
    img = _new_card()
    draw = ImageDraw.Draw(img)
    font_title = _find_font(44, bold=False)
    _center_text(draw, "things that just make sense", 870, font_title, TEXT_PRIMARY)
    slides.append(img)

    # Item slides
    font_item = _find_font(42, bold=False)
    for item in data["items"]:
        img = _new_card()
        draw = ImageDraw.Draw(img)
        _center_text(draw, item, 850, font_item, TEXT_PRIMARY, max_width=800)
        _add_watermark(img, opacity=0.15)
        slides.append(img)

    return slides


# =============================================
# FORMAT REGISTRY
# =============================================

SLIDE_FORMATS = {
    "stat_reveal": generate_stat_reveal,
    "day_tracker": generate_day_tracker,
    "hot_take": generate_hot_take,
    "this_or_that": generate_this_or_that,
    "before_after": generate_before_after,
    "listicle": generate_listicle,
    "pov": generate_pov,
    "things": generate_things,
}


def generate_slides(fmt: str, data: Optional[dict] = None) -> list[Image.Image]:
    """Generate slides for the given format."""
    if fmt not in SLIDE_FORMATS:
        raise ValueError(f"Unknown slide format: {fmt}. Available: {list(SLIDE_FORMATS.keys())}")
    return SLIDE_FORMATS[fmt](data)


# =============================================
# CLI
# =============================================

def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    parser = argparse.ArgumentParser(description="Devexana Slideshow Card Generator")
    parser.add_argument("--format", choices=list(SLIDE_FORMATS.keys()) + ["all"], default="all",
                        help="Slide format to generate (default: all)")
    parser.add_argument("--output", "-o", type=str, default="./slides/",
                        help="Output directory (default: ./slides/)")
    parser.add_argument("--send", action="store_true", help="Send to Telegram after generating")

    args = parser.parse_args()
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    formats = list(SLIDE_FORMATS.keys()) if args.format == "all" else [args.format]

    print("📸 Devexana Slideshow Card Generator")
    print("━" * 40)

    all_files = []

    for fmt in formats:
        print(f"\n[{fmt}] Generating...", end=" ", flush=True)
        slides = generate_slides(fmt)
        fmt_dir = output_dir / fmt
        fmt_dir.mkdir(exist_ok=True)

        for i, slide in enumerate(slides):
            path = fmt_dir / f"slide_{i + 1:02d}.png"
            slide.save(str(path), "PNG", optimize=True)
            all_files.append(str(path))

        print(f"✓ ({len(slides)} slides → {fmt_dir}/)")

    print(f"\n✅ Done! Generated {len(all_files)} total slides")

    # Send to Telegram
    if args.send:
        token = os.getenv("TELEGRAM_BOT_TOKEN", "")
        chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
        if token and chat_id:
            from telegram import send_message
            import requests

            print("\n→ Sending to Telegram...")
            send_message(token, chat_id, f"📸 SLIDESHOW CARDS — {len(formats)} formats, {len(all_files)} slides")

            for fmt in formats:
                fmt_dir = output_dir / fmt
                pngs = sorted(fmt_dir.glob("*.png"))
                if not pngs:
                    continue

                # Send format label
                send_message(token, chat_id, f"📂 {fmt.upper().replace('_', ' ')}")

                # Send each slide as a photo
                for png in pngs:
                    try:
                        with open(png, "rb") as f:
                            requests.post(
                                f"https://api.telegram.org/bot{token}/sendPhoto",
                                data={"chat_id": chat_id},
                                files={"photo": f},
                                timeout=30,
                            )
                    except Exception as e:
                        print(f"  ✗ Failed to send {png.name}: {e}")

            print("✓ All slides sent!")
        else:
            print("⚠ No Telegram credentials — skipping send")


if __name__ == "__main__":
    main()
