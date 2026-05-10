"""Gemini script generation for moody trader reels.

Generates philosophical text overlays, marketing hooks, and captions
in the @NQtrades tone: introspective, ambitious, lone wolf energy.

Usage:
    from scripts import generate_moody_script
    script = generate_moody_script(api_key)
"""

import json
import logging
import os
import random
from typing import Optional

import requests

from madness_content import generate_madness_content
from madness_data import get_all_results, get_upsets, generate_contract_prices

logger = logging.getLogger(__name__)

MAX_HOOK_LINE_CHARS = 25


def _ensure_hook_fits(hook: str) -> str:
    """Auto-wrap hook text so it fits the hook card without cutoff.

    If a line exceeds MAX_HOOK_LINE_CHARS, split it at the nearest word boundary.
    Also strips HTML tags and fixes common Gemini misspellings.
    """
    if not hook:
        return hook

    # Strip HTML tags that Gemini sometimes injects
    import re
    hook = re.sub(r'<br\s*/?>', '\n', hook)  # Convert <br> to newline
    hook = re.sub(r'<[^>]+>', '', hook)       # Strip any remaining HTML

    # Fix common Gemini misspellings
    hook = hook.replace("DEVEZANA", "DEVEXANA")
    hook = hook.replace("Devezana", "Devexana")
    hook = hook.replace("devezana", "devexana")

    # Already has line breaks — check each line
    lines = hook.split("\n")
    wrapped = []
    for line in lines:
        line = line.strip()
        if len(line) <= MAX_HOOK_LINE_CHARS:
            wrapped.append(line)
        else:
            # Word-wrap this line
            words = line.split()
            current = ""
            for word in words:
                test = f"{current} {word}".strip()
                if len(test) <= MAX_HOOK_LINE_CHARS:
                    current = test
                else:
                    if current:
                        wrapped.append(current)
                    current = word
            if current:
                wrapped.append(current)

    return "\n".join(wrapped)


def generate_moody_script(api_key: str) -> dict:
    """Generate a complete script for a moody trader reel via Gemini.

    Returns dict with:
        - quote: philosophical text overlay
        - hook: top bar marketing hook
        - caption: Instagram caption with engagement trigger
        - pnl: suggested P&L amount
    """
    prompt = """You are writing for a dark, cinematic trading content account on Instagram (@NQtrades style).

Generate content for ONE moody trading reel. Return valid JSON only.

TONE: Introspective, ambitious, lone wolf trader energy. NOT cringe motivation. NOT salesy.
Think: "If money is evil, then that building is hell." — dark, real, philosophical.

GENERATE:
1. "quote" — A short philosophical quote about trading, money, ambition, or being different. Max 12 words. Dark and real.
2. "hook" — A marketing hook for the top bar of the reel (promoting Devexana — an app to build AI trading bots). MUST be max 5 words per line, max 2 lines. Use \n to break lines. Total max 25 characters per line. Short and punchy.
3. "caption" — An Instagram caption (under 150 chars). Must end with a question or engagement prompt. Include 1-2 emojis max. No hashtags.
4. "pnl" — A realistic P&L number between 200 and 5000.

EXAMPLES of good quotes:
- "If money is evil, then that building is hell."
- "The market doesn't care about your feelings."
- "While they sleep, the algorithm works."
- "Normal is just broke with extra steps."
- "Silence is the trader's greatest weapon."

EXAMPLES of good hooks:
- "Talk to a bot. Make money."
- "Your bot trades while you sleep."
- "AI doesn't have emotions. That's the edge."

EXAMPLES of good captions:
- "the algorithm doesn't sleep. why should your money? 🖤 would you let AI trade for you?"
- "built different. trading different. link in bio 🤖 what's your edge?"

Return ONLY valid JSON like:
{"quote": "...", "hook": "...", "caption": "...", "pnl": 1234.56}"""

    try:
        resp = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()

        text = data["candidates"][0]["content"]["parts"][0]["text"]
        # Extract JSON from response (handle markdown code blocks)
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
            text = text.rsplit("```", 1)[0]
        text = text.strip()

        result = json.loads(text)
        # Auto-wrap hooks that are too long for the hook card
        result["hook"] = _ensure_hook_fits(result.get("hook", ""))
        logger.info("Generated script: quote='%s'", result.get("quote", "")[:40])
        return result

    except (requests.RequestException, json.JSONDecodeError, KeyError, IndexError) as e:
        logger.warning("Gemini script generation failed: %s. Using fallback.", e)
        return _fallback_script()


def generate_batch_scripts(api_key: str, count: int = 5) -> list[dict]:
    """Generate multiple scripts in one call for efficiency."""
    prompt = f"""You are writing for a dark, cinematic trading content account on Instagram (@NQtrades style).

Generate {count} DIFFERENT moody trading reel scripts. Return valid JSON array only.

TONE: Introspective, ambitious, lone wolf trader energy. NOT cringe motivation. NOT salesy.

For each script, generate:
1. "quote" — Short philosophical quote about trading/money/ambition. Max 12 words. Dark and real.
2. "hook" — Marketing hook for Devexana (AI trading bot app). MUST be max 5 words per line, max 2 lines. Use \\n to break lines. Max 25 chars per line.
3. "caption" — Instagram caption under 150 chars. Must end with engagement question. 1-2 emojis. No hashtags.
4. "pnl" — Realistic P&L between 200 and 5000.

Return ONLY a JSON array like:
[{{"quote": "...", "hook": "...", "caption": "...", "pnl": 1234.56}}, ...]"""

    try:
        resp = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=45,
        )
        resp.raise_for_status()
        data = resp.json()

        text = data["candidates"][0]["content"]["parts"][0]["text"]
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
            text = text.rsplit("```", 1)[0]
        text = text.strip()

        results = json.loads(text)
        if isinstance(results, list):
            for r in results:
                r["hook"] = _ensure_hook_fits(r.get("hook", ""))
            logger.info("Generated %d scripts via Gemini", len(results))
            return results

        results["hook"] = _ensure_hook_fits(results.get("hook", ""))
        return [results]

    except (requests.RequestException, json.JSONDecodeError, KeyError, IndexError) as e:
        logger.warning("Gemini batch generation failed: %s. Using fallbacks.", e)
        return [_fallback_script() for _ in range(count)]


def _fallback_script() -> dict:
    """Fallback script when Gemini is unavailable."""
    quotes = [
        "If money is evil, then that building is hell.",
        "The market doesn't care about your feelings.",
        "While they sleep, the algorithm works.",
        "Normal is just broke with extra steps.",
        "Discipline is the bridge between goals and results.",
        "The best trades are the ones nobody sees coming.",
        "Risk is the price of opportunity.",
        "Silence is the trader's greatest weapon.",
        "The chart tells you everything. You just have to listen.",
        "Fear and greed. That's all it ever was.",
        "They don't understand. And that's your edge.",
        "The market is a mirror. It reflects what you bring to it.",
        "Conviction without action is just a dream.",
        "The algorithm sees what emotion cannot.",
        "Wealth is silent. Poverty is loud.",
    ]

    hooks = [
        "Talk to a bot. Make money.",
        "Your bot trades while you sleep.",
        "AI doesn't have emotions. That's the edge.",
        "Build a trading bot in 30 seconds.",
        "The market never sleeps. Neither does your bot.",
        "Stop trading. Start automating.",
        "Let AI do the hard part.",
        "One bot. No emotions. Pure profit.",
    ]

    captions = [
        "the algorithm doesn't sleep. why should your money? \U0001f5a4 would you let AI trade for you?",
        "built different. trading different. link in bio \U0001f916 what's your edge?",
        "they're watching charts. the bot is trading charts. link in bio \U0001f5a4 which side are you on?",
        "silence, patience, profit. that's the formula \U0001f916 could you trust a bot with your money?",
        "while you debate, the algorithm decides \U0001f5a4 are you ready to automate?",
        "the market rewards the disciplined. the bot never flinches \U0001f916 what would you automate?",
        "no emotions. no hesitation. just execution \U0001f5a4 would you build a bot?",
        "they don't understand the vision yet. and that's fine \U0001f916 link in bio. what's holding you back?",
    ]

    return {
        "quote": random.choice(quotes),
        "hook": random.choice(hooks),
        "caption": random.choice(captions),
        "pnl": round(random.uniform(200, 5000), 2),
    }


# === VIRAL REEL SCRIPTS ===

def generate_viral_script(api_key: str) -> dict:
    """Generate a viral reel script via Gemini: hook + clip_search + caption in one coherent call.

    Returns dict with:
        - hook: text overlay for top of reel (ALL CAPS energy)
        - clip_vibe: category for clip search
        - clip_search: specific Tenor/KLIPY search term
        - caption: Instagram caption with Devexana mention
    """
    prompt = """You write viral Instagram Reels for a trading/sports betting audience. The account promotes Devexana — an app to build AI trading bots.

Generate ONE viral reel script. Return valid JSON only.

TONE: Self-deprecating humor, relatable gambling/trading moments, "me and bro" energy. Think meme pages like @bfrenchie, @daquan but for traders and bettors. NOT cringe. NOT salesy. The Devexana mention should feel natural, not forced.

GENERATE:
1. "hook" — The text overlay at the top of the reel. ALL CAPS energy. 1-3 lines. Max 30 chars per line. Use \\n for line breaks. ~70% of the time make it pure viral humor (no brand mention), ~30% of the time weave in Devexana or "bot" naturally.
2. "clip_vibe" — One of: "win_celebration", "lose_reaction", "bro_moment", "pov_dramatic", "money_flex", "party", "shocked", "sad", "thinking". This tells us what kind of background clip to search for.
3. "clip_search" — A search term to find an ICONIC TV/movie/meme moment that matches the hook's vibe. These are recognizable pop culture clips that already get engagement. Be SPECIFIC — use show/movie names and scene descriptions. Examples: "breaking bad I am the danger", "wolf of wall street chest pound", "the office michael scott no", "squid game red light green light", "interstellar docking scene", "avengers I am inevitable", "walter white heisenberg", "jordan belfort phone scene". The clip should emotionally match the hook — if the hook is about winning, use a triumphant movie scene. If about losing, use a devastating moment.
4. "caption" — Instagram caption. 2-3 lines max. Under 200 chars. Must mention Devexana or "link in bio" naturally. End with an engagement hook (question or provocative statement). 1-2 emojis max. Include 3-5 hashtags at the end.

EXAMPLES of great hooks (from real viral reels with high engagement):
- "POV: you hit a parlay and\\nnobody believes you"
- "When you just lost 5K in\\n30 minutes and she asks\\nif you still love her"
- "How me and bro talk after\\nmaking $13 profit"
- "Me and bro after we hit\\na fat 16 leg parlay"
- "POV: your Devexana bot hit\\na parlay while you slept"
- "When bro asks how you keep\\nwinning and it's just a bot\\non Devexana"
- "My bro who bought Bitcoin\\nat the absolute top"
- "How I want her to be when\\nI talk about gambling"
- "POV: checking your account\\nafter a blackout bet"
- "When everyone's losing parlays\\nand your bot is just\\nquietly printing"
- "How bro acts after winning\\n$47 on a 12 leg parlay"
- "When you cash out early\\nand the bet would have hit"

EXAMPLES of great captions:
- "my devexana bot doesn't miss. meanwhile I can't even pick lunch 🤖 link in bio #devexana #tradingbot #parlay #fyp"
- "bro really thought he was warren buffett 💀 build a bot instead. link in bio #sportsbetting #gambling #relatable"
- "the bot made rent while I was arguing about ranch at chipotle 🤖 would you trust a bot? link in bio #devexana #trading"
- "manual trading is a personality disorder at this point 💀 link in bio #devexana #tradingbot #fyp #relatable"
- "imagine still trading manually in 2026 💀 link in bio #devexana #automation #parlay #fyp"

Return ONLY valid JSON like:
{"hook": "...", "clip_vibe": "...", "clip_search": "...", "caption": "..."}"""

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
        # Auto-wrap hook lines that are too long
        result["hook"] = _ensure_hook_fits(result.get("hook", ""))
        logger.info("Generated viral script: hook='%s'", result.get("hook", "")[:40])
        return result

    except (requests.RequestException, json.JSONDecodeError, KeyError, IndexError) as e:
        logger.warning("Gemini viral script generation failed: %s. Using fallback.", e)
        return _fallback_viral_script()


def generate_batch_viral_scripts(api_key: str, count: int = 5) -> list[dict]:
    """Generate multiple viral scripts in one Gemini call for efficiency."""
    prompt = f"""You write viral Instagram Reels for a trading/sports betting audience. The account promotes Devexana — an app to build AI trading bots.

Generate {count} DIFFERENT viral reel scripts. Return valid JSON array only.

TONE: Self-deprecating humor, relatable gambling/trading moments, "me and bro" energy. NOT cringe. NOT salesy.

For each script, generate:
1. "hook" — Text overlay for top of reel. ALL CAPS energy. 1-3 lines. Max 30 chars per line. Use \\n for line breaks. ~70% pure viral, ~30% mention Devexana/bot naturally.
2. "clip_vibe" — One of: "win_celebration", "lose_reaction", "bro_moment", "pov_dramatic", "money_flex", "party", "shocked", "sad", "thinking".
3. "clip_search" — Specific Tenor search term matching the hook's emotional vibe (e.g. "man celebrating touchdown").
4. "caption" — Instagram caption under 200 chars. Mention Devexana or "link in bio". End with engagement hook. 1-2 emojis. 3-5 hashtags.

Make each script UNIQUE — different hooks, different vibes, different emotions. Mix wins and losses. Mix branded and unbranded.

EXAMPLES of hooks: "POV: you hit a parlay and\\nnobody believes you", "When bro asks how you keep\\nwinning and it's just a bot\\non Devexana", "Me and bro after we hit\\na fat 16 leg parlay"

Return ONLY a JSON array like:
[{{"hook": "...", "clip_vibe": "...", "clip_search": "...", "caption": "..."}}, ...]"""

    try:
        resp = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=45,
        )
        resp.raise_for_status()
        data = resp.json()

        text = data["candidates"][0]["content"]["parts"][0]["text"]
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
            text = text.rsplit("```", 1)[0]
        text = text.strip()

        results = json.loads(text)
        if isinstance(results, list):
            for r in results:
                r["hook"] = _ensure_hook_fits(r.get("hook", ""))
            logger.info("Generated %d viral scripts via Gemini", len(results))
            return results

        results["hook"] = _ensure_hook_fits(results.get("hook", ""))
        return [results]

    except (requests.RequestException, json.JSONDecodeError, KeyError, IndexError) as e:
        logger.warning("Gemini batch viral generation failed: %s. Using fallbacks.", e)
        return [_fallback_viral_script() for _ in range(count)]


def _fallback_viral_script() -> dict:
    """Fallback viral script when Gemini is unavailable."""
    from config import VIRAL_HOOKS, VIRAL_FALLBACK_CAPTIONS

    hook = random.choice(VIRAL_HOOKS)
    hook_lower = hook.lower()

    # Infer clip vibe from hook content
    if any(w in hook_lower for w in ["hit", "won", "cash", "printing", "straight"]):
        vibe = "win_celebration"
        search = random.choice(["celebration dance", "fist pump", "lets go celebration"])
    elif any(w in hook_lower for w in ["lost", "lose", "down", "bust", "paycheck"]):
        vibe = "lose_reaction"
        search = random.choice(["disappointed face", "head in hands", "sad reaction"])
    elif any(w in hook_lower for w in ["bro", "me and", "squad"]):
        vibe = "bro_moment"
        search = random.choice(["best friends celebrating", "boys night out", "group hype"])
    elif "pov" in hook_lower:
        vibe = "pov_dramatic"
        search = random.choice(["dramatic stare", "staring at phone shocked", "thinking deeply"])
    elif any(w in hook_lower for w in ["money", "rent", "$", "profit"]):
        vibe = "money_flex"
        search = random.choice(["throwing money", "cash celebration", "payday dance"])
    else:
        vibe = "win_celebration"
        search = random.choice(["celebration reaction", "happy dance", "lets goo reaction"])

    return {
        "hook": hook,
        "clip_vibe": vibe,
        "clip_search": search,
        "caption": random.choice(VIRAL_FALLBACK_CAPTIONS),
    }


# === MARCH MADNESS MONTAGE SCRIPTS ===

def generate_madness_montage_script(api_key: str) -> dict:
    """Generate a March Madness montage script using real game data.

    Wraps madness_content.py output into the shape expected by the montage pipeline.
    Returns dict with: hook, quote, caption, pnl, game.
    """
    content = generate_madness_content(api_key)
    game = content.get("game", {})

    # Quote = game score as cinematic overlay text
    winner = game.get("winner", "Team")
    score = game.get("score", "")
    narrative = game.get("narrative", "")

    # Build a short, impactful quote from the game result
    if game.get("upset"):
        quote = f"#{game.get('winner_seed', '')} {winner} {score}"
    else:
        quote = f"{winner} {score}"

    # Hook comes from Gemini via madness_content (betting-style)
    hook = _ensure_hook_fits(content.get("hook_text", f"bot called {winner}"))

    # Ensure hook has an emoji — Gemini sometimes forgets
    _madness_emojis = ["\U0001f914", "\U0001f62d", "\U0001f602", "\U0001f916", "\U0001f480", "\U0001f525", "\U0001f4b8", "\U0001f92f"]
    if not any(ord(c) > 0x1F000 for c in hook):
        hook = hook.rstrip() + " " + random.choice(_madness_emojis)

    return {
        "hook": hook,
        "quote": quote,
        "caption": content.get("caption", ""),
        "pnl": content.get("pnl", round(random.uniform(200, 2000), 2)),
        "game": game,
        "prices": content.get("prices"),
    }


def _fallback_madness_montage_script() -> dict:
    """Fallback March Madness montage script when Gemini is unavailable."""
    upsets = get_upsets()
    all_games = get_all_results()
    game = random.choice(upsets) if upsets and random.random() < 0.6 else random.choice(all_games)
    prices = generate_contract_prices(game)

    hooks = [
        f"bots are trading\nMarch Madness?? \U0001f914",
        f"bot made ${prices['profit']:.0f}\noff {game['winner']}?? \U0001f62d",
        f"AI picked {game['winner']}\nand it hit \U0001f602",
        f"bot vs brackets\nwho wins? \U0001f916",
    ]
    if game.get("upset"):
        hooks.extend([
            f"bot called the\n{game['winner']} upset \U0001f480",
            f"#{game['winner_seed']} over #{game['loser_seed']}??\nbot saw it coming \U0001f480",
        ])

    if game.get("upset"):
        quote = f"#{game['winner_seed']} {game['winner']} {game['score']}"
    else:
        quote = f"{game['winner']} {game['score']}"

    captions = [
        f"{game['winner']} {game['score']}. bot bought at {prices['buy_price']}\u00a2. are you trading march madness yet? \U0001f62d",
        f"${prices['profit']:.0f} profit. the bot doesn't fill brackets \U0001f916 what's your edge?",
        f"{game.get('narrative', '')}. the bot was ready before tip-off \U0001f916",
    ]

    return {
        "hook": _ensure_hook_fits(random.choice(hooks)),
        "quote": quote,
        "caption": random.choice(captions),
        "pnl": prices["profit"],
        "game": game,
        "prices": prices,
    }
