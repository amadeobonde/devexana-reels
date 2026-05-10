"""Gemini-powered dynamic content engine for March Madness reels.

Generates unique content for each reel using real 2026 tournament game data.
Supports two tracks: moody montage and Kalshi screenshot reels.

Usage:
    from madness_content import generate_madness_content, generate_madness_kalshi_data
    content = generate_madness_content(api_key)
"""

import json
import logging
import random
from typing import Optional

import requests

from madness_data import get_all_results, get_upsets, generate_contract_prices

logger = logging.getLogger(__name__)

CONTENT_TYPES = ["upset_recap", "bracket_busted", "odds_movement", "pre_game"]


def generate_madness_content(api_key: str, content_type: str = "random") -> dict:
    """Generate March Madness content via Gemini with real game data.

    content_type: "upset_recap", "bracket_busted", "odds_movement", "pre_game", or "random"

    Returns dict with: hook_text, quote, pnl, caption, market_name, pick, cost, payout, date
    (matches shape needed by both montage.py and screenshots.py)
    """
    if content_type == "random":
        content_type = random.choice(CONTENT_TYPES)

    # Pick a real game — prefer upsets for more dramatic content
    upsets = get_upsets()
    all_games = get_all_results()
    game = random.choice(upsets) if upsets and random.random() < 0.6 else random.choice(all_games)
    prices = generate_contract_prices(game)

    prompt = f"""You are writing FUNNY, casual trading meme content for Instagram. A prediction market bot
just profited from this real NCAA tournament game:

GAME: #{game['winner_seed']} {game['winner']} beat #{game['loser_seed']} {game['loser']} {game['score']}
{'UPSET! ' if game['upset'] else ''}{game['narrative']}
Bot bought {game['winner']} at {prices['buy_price']}¢, profit: ${prices['profit']:.2f}

Generate a {content_type} style post. Return ONLY valid JSON, no other text:
{{
    "hook_text": "...",
    "quote": "...",
    "caption": "..."
}}

RULES:
- hook_text: SHORT funny hook, 2 lines, each line MAX 20 characters. Uses a question or surprised tone. Think meme page energy.
- quote: philosophical overlay, max 12 words
- caption: Instagram caption, under 150 chars, casual/funny, end with question, 1-2 emojis, no hashtags

CRITICAL: Each line of hook_text MUST be under 20 characters. Keep it SHORT. Use abbreviations.

TONE: Funny, casual, "wait what?" energy. Like a meme page that trades.

EXAMPLES of good hook_text (SHORT, 2 lines):
- "bots are trading\\nMarch Madness?? 🤔"
- "bot made ${prices['profit']:.0f}\\noff {game['winner']}?? 😭"
- "bot called the\\n{game['winner']} upset 💀"
- "bot vs brackets\\nwho wins? 🤖"
- "AI picked {game['winner']}\\nand it hit 😂"
- "everyone had {game['loser']}\\nbot had {game['winner']} 🍽️"
"""

    result = _call_gemini(api_key, prompt)

    if not result:
        result = _fallback_content(game, prices)

    # Merge Gemini output with price data
    # Kalshi-style market name: "Winner: Team A vs. Team B"
    market_name = f"{game['winner']} vs. {game['loser']}"
    pick = game['winner']

    return {
        "hook_text": result.get("hook_text", f"Bot caught {game['winner']}'s win."),
        "quote": result.get("quote", "The algorithm sees what emotion cannot."),
        "caption": result.get("caption", f"{game['winner']} {game['score']}. the bot was ready. were you? 🤖"),
        "pnl": prices["profit"],
        "market_name": market_name,
        "pick": pick,
        "cost": prices["cost"],
        "payout": prices["payout"],
        "date": prices["date"],
        "game": game,
        "prices": prices,
    }


def generate_madness_kalshi_data(api_key: str) -> dict:
    """Generate market_data dict for screenshots.py.

    Returns dict matching screenshots.generate_win_screenshot() input:
    {market_name, pick, cost, payout, date}
    """
    content = generate_madness_content(api_key, "random")
    return {
        "market_name": content["market_name"],
        "pick": content["pick"],
        "cost": content["cost"],
        "payout": content["payout"],
        "date": content["date"],
    }


def _call_gemini(api_key: str, prompt: str) -> Optional[dict]:
    """Call Gemini API and parse JSON response."""
    if not api_key:
        return None

    try:
        resp = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()

        text = data["candidates"][0]["content"]["parts"][0]["text"]
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
            text = text.rsplit("```", 1)[0]
        text = text.strip()

        result = json.loads(text)
        logger.info("Gemini madness content: hook='%s'", result.get("hook_text", "")[:50])
        return result

    except (requests.RequestException, json.JSONDecodeError, KeyError, IndexError) as e:
        logger.warning("Gemini madness content failed: %s. Using fallback.", e)
        return None


def _fallback_content(game: dict, prices: dict) -> dict:
    """Fallback content when Gemini is unavailable."""
    hooks = [
        f"bots are trading\nMarch Madness?? 🤔",
        f"bot made ${prices['profit']:.0f}\noff {game['winner']}?? 😭",
        f"AI picked {game['winner']}\nand it hit 😂",
        f"bot vs brackets\nwho wins? 🤖",
    ]
    if game.get("upset"):
        hooks.extend([
            f"everyone had {game['loser']}\nbot had {game['winner']} 🍽️",
            f"bot called the\n{game['winner']} upset 💀",
            f"#{game['winner_seed']} over #{game['loser_seed']}??\nbot saw it coming 💀",
        ])

    quotes = [
        "The algorithm sees what emotion cannot.",
        "While they filled brackets, the bot filled orders.",
        "Conviction without action is just a bracket.",
        "The market rewards the contrarian.",
        "Upsets aren't chaos. They're opportunity.",
        "The bot doesn't watch the game. It watches the odds.",
    ]

    captions = [
        f"{game['winner']} {game['score']}. bot bought at {prices['buy_price']}¢. are you trading march madness yet? 😭",
        f"#{game['winner_seed']} over #{game['loser_seed']}. ${prices['profit']:.0f} profit. the bot doesn't fill brackets 🤖 what's your edge?",
        f"{game['narrative']}. the bot was ready before tip-off. would you let AI fill your bracket? 🤖",
    ]

    return {
        "hook_text": random.choice(hooks),
        "quote": random.choice(quotes),
        "caption": random.choice(captions),
    }
