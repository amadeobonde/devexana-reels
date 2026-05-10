"""Image generation with Pillow for Devexana Reel Generator.

Layout per wireframe:
  TOP (~40%): Big white area with hook text, centered
  MIDDLE: Meme image (cropped to remove watermark)
  BOTTOM (end transition): Bot win ticker + "Join Devexana today"
"""

import io
import logging
import os
from typing import Optional

from PIL import Image, ImageDraw, ImageFont
from pilmoji import Pilmoji
from pilmoji.source import AppleEmojiSource

from config import (
    BG_COLOR, CTA_COLOR, DARK_PURPLE, GOLD, GREEN_PROFIT, HOOK_TEXT_COLOR,
    MUTED_TEXT_COLOR, PURPLE_ACCENT, PURPLE_LIGHT, SILVER, BRONZE,
    STATS_LABEL_COLOR, STATS_VALUE_COLOR, SUBTITLE_COLOR, VIDEO_HEIGHT,
    VIDEO_WIDTH, WHITE_CARD_BG,
    OVERLAY_BAR_ALPHA, OVERLAY_BAR_COLOR, OVERLAY_TEXT_COLOR,
    OVERLAY_FONT_SIZE, OVERLAY_PADDING_X, OVERLAY_PADDING_TOP, OVERLAY_PADDING_BOTTOM,
)

logger = logging.getLogger(__name__)

_font_cache: dict[tuple[int, bool], ImageFont.FreeTypeFont] = {}
_logo_cache: dict[int, Image.Image] = {}

LOGO_PATH = os.path.join(os.path.dirname(__file__), "devlogo.png")


def _find_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    """Find and cache a suitable font."""
    key = (size, bold)
    if key in _font_cache:
        return _font_cache[key]

    if bold:
        font_names = [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "Arial Bold.ttf",
        ]
    else:
        font_names = [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "Arial.ttf",
        ]

    for name in font_names:
        try:
            font = ImageFont.truetype(name, size)
            _font_cache[key] = font
            return font
        except (OSError, IOError):
            continue

    font = ImageFont.load_default()
    _font_cache[key] = font
    return font


def _get_logo(size: int = 44) -> Image.Image:
    """Load devlogo.png with rounded corners."""
    if size in _logo_cache:
        return _logo_cache[size]

    radius = max(10, size // 5)
    try:
        logo = Image.open(LOGO_PATH).convert("RGBA")
        logo = logo.resize((size, size), Image.LANCZOS)
        mask = Image.new("L", (size, size), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.rounded_rectangle([(0, 0), (size - 1, size - 1)], radius=radius, fill=255)
        logo.putalpha(mask)
        _logo_cache[size] = logo
        return logo
    except (OSError, IOError):
        logo = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(logo)
        draw.rounded_rectangle([(0, 0), (size - 1, size - 1)], radius=radius, fill=DARK_PURPLE + (255,))
        font = _find_font(int(size * 0.55), bold=True)
        draw.text((size // 4, size // 6), "D", fill=(255, 255, 255, 255), font=font)
        _logo_cache[size] = logo
        return logo


def _center_text(draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont, area_width: int) -> int:
    """Calculate x to center text."""
    bbox = draw.textbbox((0, 0), text, font=font)
    return max(0, (area_width - (bbox[2] - bbox[0])) // 2)


def create_background() -> Image.Image:
    """Create the dark background (1080x1920)."""
    return Image.new("RGBA", (VIDEO_WIDTH, VIDEO_HEIGHT), BG_COLOR + (255,))


def create_overlay_hook(hook_text: str) -> Image.Image:
    """Create a viral-style text overlay: white text with dark stroke, NO background bar.

    Matches the sample reels — text floats directly on the video with a thick
    dark outline/stroke for readability. No visible rectangle behind the text.

    Returns an RGBA image (1080 x dynamic_height) for compositing over full-frame video.
    """
    card_width = VIDEO_WIDTH
    font = _find_font(OVERLAY_FONT_SIZE, bold=True)

    # Capitalize first letter of each word (mixed case like samples, not ALL CAPS)
    hook_display = hook_text.title() if hook_text == hook_text.lower() else hook_text

    # Measure text
    temp_img = Image.new("RGBA", (1, 1))
    temp_draw = ImageDraw.Draw(temp_img)
    max_text_width = card_width - (OVERLAY_PADDING_X * 2)

    # Word-wrap lines that exceed max width
    wrapped_lines = []
    for line in hook_display.split("\n"):
        line = line.strip()
        if not line:
            continue
        bbox = temp_draw.textbbox((0, 0), line, font=font)
        if (bbox[2] - bbox[0]) <= max_text_width:
            wrapped_lines.append(line)
        else:
            words = line.split()
            current = ""
            for word in words:
                test = f"{current} {word}".strip()
                test_bbox = temp_draw.textbbox((0, 0), test, font=font)
                if (test_bbox[2] - test_bbox[0]) <= max_text_width:
                    current = test
                else:
                    if current:
                        wrapped_lines.append(current)
                    current = word
            if current:
                wrapped_lines.append(current)

    hook_wrapped = "\n".join(wrapped_lines)

    text_bbox = temp_draw.multiline_textbbox((0, 0), hook_wrapped, font=font, spacing=10)
    text_h = text_bbox[3] - text_bbox[1]

    padding_top = 20
    padding_bottom = 20
    card_height = padding_top + text_h + padding_bottom

    # Fully transparent background — NO bar, text floats on the video
    card = Image.new("RGBA", (card_width, card_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)

    # Center text horizontally
    text_bbox_full = draw.multiline_textbbox((0, 0), hook_wrapped, font=font, spacing=10)
    text_w = text_bbox_full[2] - text_bbox_full[0]
    text_x = max(OVERLAY_PADDING_X, (card_width - text_w) // 2)

    # Draw text with emoji support + dark stroke for readability
    with Pilmoji(card, source=AppleEmojiSource) as pilmoji:
        # Dark stroke behind text (draw offset copies)
        stroke_width = 4
        for dx in range(-stroke_width, stroke_width + 1):
            for dy in range(-stroke_width, stroke_width + 1):
                if dx * dx + dy * dy <= stroke_width * stroke_width:
                    pilmoji.text(
                        (text_x + dx, padding_top + dy),
                        hook_wrapped,
                        fill=(0, 0, 0, 200),
                        font=font,
                        align="center",
                    )

        # White text on top
        pilmoji.text(
            (text_x, padding_top),
            hook_wrapped,
            fill=OVERLAY_TEXT_COLOR + (255,),
            font=font,
            align="center",
        )

    return card


def create_hook_card(hook_text: str, sub_text: Optional[str] = None) -> Image.Image:
    """Create the big white area at the top.

    Takes up full width, generous padding, large bold centered text.
    This is the hero element — big and prominent.
    """
    card_width = VIDEO_WIDTH  # Full width, edge to edge
    font_hook = _find_font(64, bold=True)
    font_sub = _find_font(32, bold=False)

    padding_x = 70
    padding_top = 120
    padding_bottom = 110

    # Measure text
    temp_img = Image.new("RGBA", (1, 1))
    temp_draw = ImageDraw.Draw(temp_img)

    hook_bbox = temp_draw.multiline_textbbox((0, 0), hook_text, font=font_hook, spacing=12)
    hook_h = hook_bbox[3] - hook_bbox[1]

    sub_h = 0
    if sub_text:
        sub_bbox = temp_draw.textbbox((0, 0), sub_text, font=font_sub)
        sub_h = (sub_bbox[3] - sub_bbox[1]) + 24

    card_height = padding_top + hook_h + sub_h + padding_bottom

    card = Image.new("RGBA", (card_width, card_height), WHITE_CARD_BG + (255,))
    draw = ImageDraw.Draw(card)

    # Centered hook text with emoji support
    hook_bbox_full = draw.multiline_textbbox((0, 0), hook_text, font=font_hook, spacing=12)
    hook_w = hook_bbox_full[2] - hook_bbox_full[0]
    hook_x = max(padding_x, (card_width - hook_w) // 2)

    with Pilmoji(card, source=AppleEmojiSource) as pilmoji:
        pilmoji.text(
            (hook_x, padding_top),
            hook_text,
            fill=HOOK_TEXT_COLOR + (255,),
            font=font_hook,
            align="center",
        )

        # Subtitle with emoji support
        if sub_text:
            sub_x = _center_text(draw, sub_text, font_sub, card_width)
            pilmoji.text(
                (sub_x, padding_top + hook_h + 16),
                sub_text,
                fill=SUBTITLE_COLOR + (255,),
                font=font_sub,
            )

    return card


def create_stats_bar(
    bot_name: str,
    win_rate: float,
    total_pnl: int,
    trades: int,
) -> Image.Image:
    """Create the bot win ticker bar.

    Layout: [logo] devexana · BotName
            WIN RATE    TOTAL P&L    TRADES
            88.7%       +$10,954     504
    """
    bar_width = VIDEO_WIDTH - 60
    bar_height = 160
    bar = Image.new("RGBA", (bar_width, bar_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(bar)

    draw.rounded_rectangle(
        [(0, 0), (bar_width - 1, bar_height - 1)],
        radius=20,
        fill=(20, 16, 38, 235),
    )

    font_brand = _find_font(28, bold=True)
    font_bot = _find_font(22, bold=False)
    font_label = _find_font(16, bold=False)
    font_value = _find_font(32, bold=True)

    # Logo
    logo = _get_logo(44)
    logo_x, logo_y = 24, 18
    bar.paste(logo, (logo_x, logo_y), logo)

    # "devexana"
    brand_x = logo_x + 44 + 14
    draw.text((brand_x, logo_y + 4), "devexana", fill=(255, 255, 255, 255), font=font_brand)

    # " · BotName"
    brand_bbox = draw.textbbox((0, 0), "devexana", font=font_brand)
    dot_x = brand_x + (brand_bbox[2] - brand_bbox[0]) + 10
    draw.text((dot_x, logo_y + 8), f"\u00b7 {bot_name}", fill=MUTED_TEXT_COLOR + (255,), font=font_bot)

    # Stats row
    stats_y_label = 80
    stats_y_value = 105
    col_width = (bar_width - 48) // 3

    col1_x = 24
    draw.text((col1_x, stats_y_label), "WIN RATE", fill=STATS_LABEL_COLOR + (255,), font=font_label)
    draw.text((col1_x, stats_y_value), f"{win_rate}%", fill=GREEN_PROFIT + (255,), font=font_value)

    col2_x = 24 + col_width
    draw.text((col2_x, stats_y_label), "TOTAL P&L", fill=STATS_LABEL_COLOR + (255,), font=font_label)
    draw.text((col2_x, stats_y_value), f"+${total_pnl:,}", fill=GREEN_PROFIT + (255,), font=font_value)

    col3_x = 24 + col_width * 2
    draw.text((col3_x, stats_y_label), "TRADES", fill=STATS_LABEL_COLOR + (255,), font=font_label)
    draw.text((col3_x, stats_y_value), str(trades), fill=STATS_VALUE_COLOR + (255,), font=font_value)

    return bar


def create_cta_image() -> Image.Image:
    """Create CTA: big logo + 'Build bots today' + 'devexana.com'."""
    width = VIDEO_WIDTH
    height = 280
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    logo = _get_logo(100)
    font_main = _find_font(48, bold=True)
    font_url = _find_font(36, bold=True)

    # Big logo centered at top
    logo_x = (width - 100) // 2
    img.paste(logo, (logo_x, 0), logo)

    # "Build bots today" centered below logo
    line1 = "Build bots today"
    x1 = _center_text(draw, line1, font_main, width)
    draw.text((x1, 115), line1, fill=(255, 255, 255, 255), font=font_main)

    # "devexana.com" centered below
    line2 = "devexana.com"
    x2 = _center_text(draw, line2, font_url, width)
    draw.text((x2, 175), line2, fill=CTA_COLOR + (255,), font=font_url)

    return img


def create_market_card(reel_data: dict) -> Image.Image:
    """Create a Kalshi market card for Format 2."""
    card_width = VIDEO_WIDTH - 60
    card_height = 440
    card = Image.new("RGBA", (card_width, card_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)

    draw.rounded_rectangle(
        [(0, 0), (card_width - 1, card_height - 1)],
        radius=24,
        fill=(25, 20, 45, 240),
    )

    font_title = _find_font(20, bold=True)
    font_question = _find_font(30, bold=True)
    font_price = _find_font(38, bold=True)
    font_detail = _find_font(22, bold=False)
    font_profit = _find_font(26, bold=True)

    draw.text((30, 24), "K", fill=PURPLE_ACCENT + (255,), font=_find_font(30, bold=True))
    draw.text((65, 28), "Kalshi Market", fill=STATS_VALUE_COLOR + (255,), font=font_title)

    question = reel_data.get("market_question", reel_data["market"])
    max_chars = 32
    lines = []
    words = question.split()
    current_line = ""
    for word in words:
        if len(current_line + " " + word) > max_chars and current_line:
            lines.append(current_line)
            current_line = word
        else:
            current_line = (current_line + " " + word).strip()
    if current_line:
        lines.append(current_line)

    draw.multiline_text(
        (30, 70), "\n".join(lines),
        fill=STATS_VALUE_COLOR + (255,), font=font_question, spacing=6,
    )

    yes_price = reel_data.get("yes_price", 65)
    no_price = reel_data.get("no_price", 35)
    btn_y = 210
    btn_width = (card_width - 90) // 2

    draw.rounded_rectangle([(30, btn_y), (30 + btn_width, btn_y + 75)], radius=14, fill=(34, 120, 60, 255))
    draw.text((50, btn_y + 10), "YES", fill=(255, 255, 255, 255), font=font_title)
    draw.text((50, btn_y + 38), f"{yes_price}\u00a2", fill=(255, 255, 255, 255), font=font_price)

    no_x = 60 + btn_width
    draw.rounded_rectangle([(no_x, btn_y), (no_x + btn_width, btn_y + 75)], radius=14, fill=(120, 34, 34, 255))
    draw.text((no_x + 20, btn_y + 10), "NO", fill=(255, 255, 255, 255), font=font_title)
    draw.text((no_x + 20, btn_y + 38), f"{no_price}\u00a2", fill=(255, 255, 255, 255), font=font_price)

    cost = reel_data.get("cost", 500)
    payout = reel_data.get("payout", 1200)
    pick = reel_data.get("pick", "Yes")
    detail_y = 310
    draw.text((30, detail_y), f"Bot picked: {pick}", fill=PURPLE_LIGHT + (255,), font=font_detail)
    draw.text((30, detail_y + 34), f"Bet ${cost:,.2f} \u2192 Won ${payout:,.2f}", fill=GREEN_PROFIT + (255,), font=font_detail)
    draw.text((30, detail_y + 68), f"Profit: +${payout - cost:,.2f}", fill=GREEN_PROFIT + (255,), font=font_profit)

    return card


def create_live_indicator() -> Image.Image:
    """Create the 'LIVE on Kalshi' indicator."""
    width = 260
    height = 40
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = _find_font(18, bold=True)
    draw.ellipse([(0, 12), (16, 28)], fill=(255, 60, 60, 255))
    draw.text((24, 8), "LIVE on Kalshi", fill=STATS_VALUE_COLOR + (255,), font=font)
    return img


def create_leaderboard_title() -> Image.Image:
    """Create the leaderboard title with logo."""
    width = VIDEO_WIDTH - 60
    height = 160
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    logo = _get_logo(64)
    logo_x = (width - 64) // 2
    img.paste(logo, (logo_x, 0), logo)

    font_title = _find_font(44, bold=True)
    font_sub = _find_font(22, bold=False)

    title_text = "DEVEXANA LEADERBOARD"
    tx = _center_text(draw, title_text, font_title, width)
    draw.text((tx, 75), title_text, fill=PURPLE_ACCENT + (255,), font=font_title)

    sub_text = "Top 5 bots this week"
    sx = _center_text(draw, sub_text, font_sub, width)
    draw.text((sx, 125), sub_text, fill=MUTED_TEXT_COLOR + (255,), font=font_sub)

    return img


def create_leaderboard_row(rank: int, bot_name: str, pnl: int) -> Image.Image:
    """Create a single leaderboard row — big and bold."""
    width = VIDEO_WIDTH - 60
    height = 90
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle([(0, 0), (width - 1, height - 1)], radius=16, fill=(30, 25, 50, 220))

    font_rank = _find_font(34, bold=True)
    font_name = _find_font(28, bold=True)
    font_pnl = _find_font(30, bold=True)

    medal_colors = {1: GOLD, 2: SILVER, 3: BRONZE}
    medal_color = medal_colors.get(rank, MUTED_TEXT_COLOR)
    rank_labels = {1: "1ST", 2: "2ND", 3: "3RD", 4: "4TH", 5: "5TH"}
    rank_text = rank_labels.get(rank, f"{rank}TH")

    draw.text((28, 26), rank_text, fill=medal_color + (255,), font=font_rank)
    draw.text((130, 28), bot_name, fill=STATS_VALUE_COLOR + (255,), font=font_name)

    pnl_text = f"+${pnl:,}"
    pnl_bbox = draw.textbbox((0, 0), pnl_text, font=font_pnl)
    pnl_w = pnl_bbox[2] - pnl_bbox[0]
    draw.text((width - pnl_w - 28, 28), pnl_text, fill=GREEN_PROFIT + (255,), font=font_pnl)

    return img


def create_leaderboard_question() -> Image.Image:
    """Create 'can your bot make the leaderboard?' text."""
    width = VIDEO_WIDTH - 80
    height = 80
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = _find_font(30, bold=True)

    line1 = "can your bot make"
    line2 = "the leaderboard?"
    x1 = _center_text(draw, line1, font, width)
    x2 = _center_text(draw, line2, font, width)
    draw.text((x1, 0), line1, fill=STATS_VALUE_COLOR + (255,), font=font)
    draw.text((x2, 40), line2, fill=PURPLE_ACCENT + (255,), font=font)
    return img


def load_and_resize_image(
    image_bytes: bytes,
    max_width: int = 1000,
    max_height: int = 800,
    crop_watermark: bool = False,
) -> Image.Image:
    """Load image from bytes and resize to fit within max_width x max_height.

    Always scales to fill the width (max_width) first, then constrains
    by max_height only if the image would overflow vertically.
    Only crops watermark for memegen.link images.
    """
    img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")

    # Only crop bottom for memegen.link (has watermark)
    if crop_watermark and img.height > 130:
        img = img.crop((0, 0, img.width, img.height - 30))

    # Always scale to fill width first
    width_ratio = max_width / img.width
    new_w = max_width
    new_h = int(img.height * width_ratio)

    # If too tall after filling width, constrain by height instead
    if new_h > max_height:
        height_ratio = max_height / img.height
        new_w = int(img.width * height_ratio)
        new_h = max_height

    img = img.resize((new_w, new_h), Image.LANCZOS)
    return img


def create_fallback_meme_card(top_text: str, bottom_text: str) -> Image.Image:
    """Fallback meme card when API fails."""
    width = 900
    height = 700
    img = Image.new("RGBA", (width, height), (40, 35, 60, 255))
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle(
        [(0, 0), (width - 1, height - 1)],
        radius=24,
        fill=(40, 35, 60, 255),
        outline=PURPLE_ACCENT + (255,),
        width=3,
    )

    font_top = _find_font(40, bold=True)
    font_bottom = _find_font(40, bold=True)

    tx = _center_text(draw, top_text, font_top, width)
    bx = _center_text(draw, bottom_text, font_bottom, width)
    draw.text((tx, 50), top_text, fill=(255, 255, 255, 255), font=font_top)
    draw.text((bx, height - 100), bottom_text, fill=GREEN_PROFIT + (255,), font=font_bottom)

    return img
