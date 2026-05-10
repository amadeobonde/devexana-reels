"""Kalshi win screenshot generation — template-based text replacement.

Uses kalshi_win_screenshot.png as template. Erases text areas,
keeps the gradient bg and scallop, redraws text with Inter font.
"""

import io
import logging
import os
from typing import Optional

from PIL import Image, ImageDraw, ImageFont

logger = logging.getLogger(__name__)

REFERENCE_PATH = os.path.join(os.path.dirname(__file__), "kalshi_win_screenshot.png")
FONTS_DIR = os.path.join(os.path.dirname(__file__), "fonts")

# Colors from reference
TITLE_COLOR = (235, 248, 243)
LABEL_COLOR = (94, 116, 108)
VALUE_COLOR = (224, 233, 229)
PAYOUT_COLOR = (76, 146, 114)
DATE_COLOR = (128, 146, 139)
KALSHI_COLOR = (35, 58, 47)          # visible gray-green (reference peaks at ~91,98,96)

LEFT = 67
RIGHT = 1009


def _font(size, bold=True):
    name = "Inter-Bold.ttf" if bold else "Inter-Regular.ttf"
    try:
        return ImageFont.truetype(os.path.join(FONTS_DIR, name), size)
    except (OSError, IOError):
        pass
    fb = "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try:
        return ImageFont.truetype(fb, size)
    except (OSError, IOError):
        return ImageFont.load_default()


def _right_x(draw, text, font):
    return RIGHT - draw.textbbox((0, 0), text, font=font)[2]


def _center_x(draw, text, font, w):
    return (w - draw.textbbox((0, 0), text, font=font)[2]) // 2


def _erase_rows(img, draw, y_start, y_end):
    """Erase rows by sampling bg from x=3 per row."""
    for y in range(y_start, min(y_end, img.height)):
        bg = img.getpixel((3, y))[:3]
        draw.line([(0, y), (img.width, y)], fill=bg + (255,))


def generate_win_screenshot(api_key: str, market_data: dict) -> Optional[bytes]:
    if not os.path.isfile(REFERENCE_PATH):
        return None

    market_name = market_data["market_name"]
    cost = market_data["cost"]
    payout = market_data["payout"]
    date = market_data["date"]

    # Load reference, sample bg FIRST, then erase
    ref = Image.open(REFERENCE_PATH).convert("RGBA")
    bg_row = {}
    for y in range(ref.height):
        bg_row[y] = ref.getpixel((3, y))[:3]

    img = ref.copy()
    draw = ImageDraw.Draw(img)
    W = img.width

    # Erase EVERYTHING above scallop (y=0 to y=525)
    for y in range(0, 525):
        draw.line([(0, y), (W, y)], fill=bg_row[y] + (255,))

    # === FONTS ===
    f_title = _font(28, bold=True)       # market name
    f_pick = _font(32, bold=True)        # pick line — bigger than title
    f_kalshi = _font(62, bold=True)      # watermark
    f_label = _font(24, bold=False)      # labels
    f_cost = _font(26, bold=False)       # cost value
    f_payout = _font(58, bold=True)      # big green payout
    f_date = _font(22, bold=False)       # date

    # === LAYOUT — exact Y positions from reference ===

    # Market name: y=28
    draw.text((LEFT, 28), market_name, fill=TITLE_COLOR, font=f_title)

    # Pick line: y=60 (tight below title, ~5px gap)
    pick = market_data.get("pick", market_name.split(" vs")[0])
    draw.text((LEFT, 60), f"No · {pick}", fill=TITLE_COLOR, font=f_pick)

    # Kalshi watermark: y=100 (29px gap from pick bottom)
    draw.text((_center_x(draw, "Kalshi", f_kalshi, W), 100),
              "Kalshi", fill=KALSHI_COLOR, font=f_kalshi)

    # Original cost: y=282 (reference exact)
    draw.text((LEFT, 282), "Original cost", fill=LABEL_COLOR, font=f_label)
    cost_str = f"${cost:,.2f}"
    draw.text((_right_x(draw, cost_str, f_cost), 280),
              cost_str, fill=VALUE_COLOR, font=f_cost)

    # Paid out: y=369 (52px gap from cost bottom)
    draw.text((LEFT, 375), "Paid out", fill=LABEL_COLOR, font=f_label)
    payout_str = f"${payout:,.2f}"
    draw.text((_right_x(draw, payout_str, f_payout), 362),
              payout_str, fill=PAYOUT_COLOR, font=f_payout)

    # Date: y=461 (34px gap from payout bottom)
    draw.text((LEFT, 461), f"Bought: {date}", fill=DATE_COLOR, font=f_date)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    logger.info("Rendered win screenshot: %s, cost=%s, payout=%s", market_name, cost_str, payout_str)
    return buf.read()
