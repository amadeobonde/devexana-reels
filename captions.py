"""Gemini API caption generation + fallback caption bank."""

import json
import logging
import random
from typing import Optional

import requests

from config import FALLBACK_CAPTIONS, HASHTAGS_CORE, HASHTAGS_POOL

logger = logging.getLogger(__name__)

# Words that signal an incomplete thought when they end a caption
_DANGLING_ENDINGS = {"a", "an", "the", "and", "or", "but", "with", "for", "in",
                     "on", "at", "to", "of", "by", "is", "was", "are", "were",
                     "that", "this", "its", "it's", "my", "your", "their",
                     "from", "into", "just", "has", "had", "have", "while"}


def _fix_incomplete_caption(caption: str) -> str:
    """Detect and fix incomplete/truncated captions from Gemini."""
    if not caption:
        return caption

    caption = caption.strip()

    # Detect truncated dollar amounts — caption ends with "$X" or "+$X" where
    # X is 1-2 digits (suspiciously low for a trading bot P&L)
    import re
    if re.search(r'[\+\s]\$\d{1,2}\.?\s*$', caption):
        # Likely truncated — trim back to the last complete sentence
        match = re.search(r'^(.+[.!?])\s', caption)
        if match and len(match.group(1)) >= 20:
            caption = match.group(1)
        else:
            return ""  # trigger fallback

    # Check if caption ends with a dangling word (mid-sentence cutoff)
    words = caption.split()
    if words:
        last_word = words[-1].lower().rstrip(".,!?")
        if last_word in _DANGLING_ENDINGS:
            # Remove the dangling fragment — walk back to last complete sentence
            # Find last sentence-ending punctuation or emoji before the dangle
            text_to_check = caption
            for i in range(len(text_to_check) - 1, -1, -1):
                ch = text_to_check[i]
                if ch in '.!?' or ord(ch) > 0x1F000:  # punctuation or emoji
                    # Check this isn't part of a number like "$4,200."
                    remaining = text_to_check[:i + 1].rstrip()
                    if len(remaining) >= 20:
                        return remaining
            # Couldn't find good cutoff — return None to trigger fallback
            return ""

    # If last char is a letter (not punctuation/emoji), trim to last complete sentence
    last_char = caption[-1]
    if last_char.isalpha() or last_char == ',':
        for i in range(len(caption) - 1, -1, -1):
            ch = caption[i]
            if ch in '.!?' or ord(ch) > 0x1F000:
                trimmed = caption[:i + 1].rstrip()
                if len(trimmed) >= 20:
                    return trimmed
        # No sentence end found — add period
        return caption.rstrip(",. ") + "."

    return caption


def generate_caption_with_gemini(api_key: str, reel_data: dict) -> Optional[str]:
    """Call Gemini API to generate a contextual Instagram caption."""
    prompt = f"""You are a social media copywriter for Devexana, an app where anyone can build AI trading bots for Kalshi prediction markets using natural language. The vibe is WallStreetBets meets fintech — degen energy but with real tech behind it.

Generate ONE Instagram Reel caption (1-2 sentences, MAX 120 characters total) for a reel that shows:

- Hook headline on screen: "{reel_data['hook_text']}"
- Meme/clip used: {reel_data.get('clip_title', reel_data.get('meme_template', 'N/A'))}
- Kalshi market: "{reel_data.get('market', '')}"
- Bot name: {reel_data['bot_name']}
- Win rate: {reel_data['win_rate']}%
- Total P&L: +${reel_data['total_pnl']:,}

RULES:
- Caption must feel native to Instagram — casual, punchy, slightly unhinged but smart
- Reference what's actually shown in the reel (the market, the meme, the numbers)
- End with EITHER a soft CTA ("link in bio", "build yours") OR an engagement question ("would you trust AI with your money?", "what market should I trade next?")
- Alternate between CTAs and questions — questions drive comments, CTAs drive clicks
- Use 1-2 emojis max — don't overdo it
- Tone: confident, funny, slightly cocky. Like a trader who knows they're winning.
- DO NOT use hashtags — those will be appended separately
- DO NOT use quotes around the caption
- Keep it between 60-120 characters — short captions perform best on Reels
- CRITICAL: Every sentence must be COMPLETE. Never end mid-thought. Never cut off a dollar amount or number.
- DO NOT reference markets or topics that aren't in the hook/market data above. Stay on topic.
- The caption must make sense as a standalone piece of text — no trailing fragments
- Match the energy of these example captions:

EXAMPLES OF GOOD CAPTIONS:
1. "this bot made $4,200 on egg prices while I was at chipotle. no code, just vibes. link in bio"
2. "told AI to bet on the weather. it made rent. would you let a robot trade for you?"
3. "91% win rate. built in 30 seconds. what's your excuse? link in bio"
4. "my bot doesn't care about your feelings. it just trades. +$9,347 this week."
5. "bro said prediction markets are gambling. my bot's win rate says otherwise. thoughts?"

Now generate ONE caption for this specific reel:"""

    try:
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
            headers={"Content-Type": "application/json"},
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": 0.9,
                    "maxOutputTokens": 500,
                },
            },
            timeout=30,
        )
        response.raise_for_status()
        result = response.json()
        caption = result["candidates"][0]["content"]["parts"][0]["text"].strip()
        caption = caption.strip('"').strip("'").strip()
        # Remove markdown wrapping if Gemini added it
        if caption.startswith("```"):
            caption = caption.strip("`").strip()
        # Reject if obviously broken
        if not caption or len(caption) < 20:
            logger.warning("Gemini caption too short, using fallback")
            return None
        # Fix incomplete captions — detect trailing fragments
        caption = _fix_incomplete_caption(caption)
        if not caption or len(caption) < 20:
            logger.warning("Caption broken after cleanup, using fallback")
            return None
        return caption
    except (requests.RequestException, KeyError, IndexError) as e:
        logger.warning("Gemini API failed: %s — using fallback caption", e)
        return None


def _context_hashtags(reel_data: dict) -> str:
    """Pick 3-5 hashtags — 1-2 core + 2-3 context-aware extras.

    Instagram best practice: 3-5 relevant hashtags outperform 10+ generic ones.
    Randomize count so the feed doesn't look formulaic.
    """
    num_core = random.randint(1, 2)
    core = random.sample(HASHTAGS_CORE, num_core)

    # Pick extras based on actual reel content
    hook_lower = reel_data.get("hook_text", "").lower()
    market_lower = reel_data.get("market", "").lower()
    context = hook_lower + " " + market_lower

    # Context-aware hashtag pools
    if any(w in context for w in ["march madness", "bracket", "final four", "ncaa", "12-seed", "upset"]):
        pool = ["#marchmadness", "#ncaa", "#basketball", "#brackets", "#collegeball"]
    elif any(w in context for w in ["fed", "rate", "fomc", "interest"]):
        pool = ["#fedmeeting", "#interestrates", "#economy", "#investing", "#fomc"]
    elif any(w in context for w in ["bitcoin", "crypto", "eth", "btc"]):
        pool = ["#bitcoin", "#crypto", "#ethereum", "#cryptotrading", "#btc"]
    elif any(w in context for w in ["egg", "weather", "snow", "hurricane", "rain", "temperature"]):
        pool = ["#weather", "#tradingbot", "#eventcontracts", "#passiveincome", "#sideHustle"]
    elif any(w in context for w in ["nfl", "draft", "nba", "mvp", "playoffs", "sports"]):
        pool = ["#nfl", "#nba", "#sportsbetting", "#nfldraft", "#nbaplayoffs"]
    elif any(w in context for w in ["girlfriend", "boyfriend", "babe", "date", "ex", "relationship"]):
        pool = ["#couples", "#relationships", "#datinglife", "#couplegoals", "#passiveincome"]
    elif any(w in context for w in ["tariff", "shutdown", "midterm", "election", "government"]):
        pool = ["#politics", "#midterms2026", "#economy", "#government", "#tradingbot"]
    elif any(w in context for w in ["cpi", "inflation", "recession", "gdp", "unemployment"]):
        pool = ["#inflation", "#economy", "#recession", "#cpi", "#tradingbot"]
    else:
        from config import HASHTAGS_NICHE, HASHTAGS_BROAD
        pool = HASHTAGS_NICHE + HASHTAGS_BROAD

    num_extras = random.randint(2, 3)
    extras = random.sample(pool, min(num_extras, len(pool)))
    return "\n\n" + " ".join(core + extras)


CTA_LINE = "\n\nJoin today - devexana.com"


def get_caption(api_key: Optional[str], reel_data: dict) -> str:
    """Generate a caption using Gemini if available, otherwise use fallback."""
    caption = None
    if api_key:
        caption = generate_caption_with_gemini(api_key, reel_data)
    if caption is None:
        caption = random.choice(FALLBACK_CAPTIONS)
    return caption + CTA_LINE + _context_hashtags(reel_data)
