"""Meme image generation for Devexana Reel Generator.

Priority: Gemini AI memes > local image > memegen.link fallback
"""

import io
import logging
from typing import Optional

import requests

logger = logging.getLogger(__name__)

# Gemini client singleton
_gemini_client = None


def _get_gemini_client(api_key: str):
    """Get or create the Gemini client."""
    global _gemini_client
    if _gemini_client is None:
        from google import genai
        _gemini_client = genai.Client(api_key=api_key)
    return _gemini_client


MEME_STYLES = [
    "2-panel comic meme with a person on the left and a robot on the right",
    "4-panel comic strip telling a short funny story",
    "Drake meme format — top panel rejecting something, bottom panel approving something",
    "Split screen: stressed person vs chill robot making money",
    "Single panel cartoon with a funny caption — like a New Yorker cartoon but for traders",
    "Before/After meme — before using AI bots vs after",
    "Expectation vs Reality two-panel meme",
    "Phone notification meme — someone getting a notification that their bot just made money",
]


def generate_meme_with_gemini(api_key: str, reel_data: dict) -> Optional[bytes]:
    """Generate a custom meme image using Gemini AI image generation.

    Randomizes style for variety across reels.
    """
    from google import genai
    import random

    hook = reel_data.get("hook_text", "").replace("\n", " ")
    meme_top = reel_data.get("meme_top", "")
    meme_bottom = reel_data.get("meme_bottom", "")
    market = reel_data.get("market", "")
    bot_name = reel_data.get("bot_name", "")
    style = random.choice(MEME_STYLES)

    prompt = f"""Create a funny meme image. Format: {style}

Panel idea 1: "{meme_top}"
Panel idea 2: "{meme_bottom}"

The meme is about: {hook}

STYLE:
- Simple cartoon/comic illustration style like popular internet memes
- Each panel has a SHORT bold white caption at the top (max 5 words per caption)
- Characters should be simple — a regular person and/or a cute robot
- Expressive, exaggerated reactions
- Dark navy/charcoal background behind panels
- Clean lines, not photorealistic — think webcomic style
- NO logos, NO brand names, NO watermarks anywhere
- CHECK EVERY WORD FOR CORRECT SPELLING before generating
- Square, about 900x900 pixels"""

    try:
        client = _get_gemini_client(api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"],
            ),
        )

        for part in response.candidates[0].content.parts:
            if part.inline_data and part.inline_data.data:
                logger.info("Gemini generated meme: %d bytes", len(part.inline_data.data))
                return part.inline_data.data

        logger.warning("Gemini returned no image data")
        return None

    except Exception as e:
        logger.warning("Gemini image generation failed: %s", e)
        return None


def generate_leaderboard_image(api_key: str, reel_data: dict) -> Optional[bytes]:
    """Generate a leaderboard image via Gemini — looks like a real app leaderboard."""
    from google import genai

    entries = reel_data.get("entries", [])
    if not entries:
        return None

    # Build the leaderboard text for the prompt
    rows = []
    for e in entries:
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(e["rank"], f"#{e['rank']}")
        rows.append(f"{medal} {e['bot_name']}  —  +${e['pnl']:,}")
    leaderboard_text = "\n".join(rows)

    prompt = f"""Create a clean, modern leaderboard graphic showing the top 5 AI trading bots ranked by profit.

The leaderboard data:
{leaderboard_text}

DESIGN:
- Dark background (#0D0B1A or similar dark navy)
- Each row is a rounded card/pill with the rank, bot name, and profit amount
- 1st place row is highlighted (gold accent or slightly brighter)
- 2nd place silver tint, 3rd place bronze tint
- Profit numbers are bright green
- Bot names in white/light text
- Clean, minimal, modern fintech style — like a real trading app leaderboard
- Rows are evenly spaced and fill the image vertically
- Use a monospace or clean sans-serif font
- NO logos, NO brand names, NO watermarks
- CHECK ALL SPELLING — the bot names must be exactly as shown above
- Square aspect ratio, about 900x900 pixels
- This should look like a screenshot from a premium trading app"""

    try:
        client = _get_gemini_client(api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"],
            ),
        )

        for part in response.candidates[0].content.parts:
            if part.inline_data and part.inline_data.data:
                logger.info("Gemini generated leaderboard: %d bytes", len(part.inline_data.data))
                return part.inline_data.data

        logger.warning("Gemini returned no leaderboard image")
        return None

    except Exception as e:
        logger.warning("Gemini leaderboard image failed: %s", e)
        return None


# === MEMEGEN.LINK FALLBACK ===

def encode_meme_text(text: str) -> str:
    """Encode text for memegen.link URL format."""
    text = text.replace("-", "--")
    text = text.replace("_", "__")
    text = text.replace(" ", "_")
    text = text.replace("?", "~q")
    text = text.replace("#", "~h")
    text = text.replace("/", "~s")
    text = text.replace('"', "''")
    return text if text else "_"


def fetch_meme_image(template_id: str, top_text: str, bottom_text: str) -> Optional[bytes]:
    """Fetch a meme image from memegen.link API (fallback)."""
    top = encode_meme_text(top_text)
    bottom = encode_meme_text(bottom_text)
    url = f"https://api.memegen.link/images/{template_id}/{top}/{bottom}.png?width=800&watermark=none"
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        return response.content
    except requests.RequestException as e:
        logger.warning("Failed to fetch meme from memegen.link: %s", e)
        return None


def fetch_blank_meme(template_id: str) -> Optional[bytes]:
    """Fetch a blank meme template (fallback)."""
    url = f"https://api.memegen.link/images/{template_id}/_/_.png?width=800&watermark=none"
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        return response.content
    except requests.RequestException as e:
        logger.warning("Failed to fetch blank meme: %s", e)
        return None
