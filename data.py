"""Random data generation for Devexana Reel Generator.

Tracks used hooks/bots per batch to avoid duplicate reels.
Includes seasonal bias to weight trending topics (March Madness, Fed meetings, etc.)
"""

import random
from datetime import datetime, timedelta
from typing import Optional

from config import (
    BOT_NAMES, LEADERBOARD_HOOKS, LEADERBOARD_SIZE, MARKET_NAMES,
    MARKET_QUESTIONS, MEME_HOOKS, PICKS, STRATEGIES, TOPICS,
)

# === SEASONAL TOPIC BIAS ===
# Keywords that get boosted during their season. ~40% of content uses seasonal topics.
SEASONAL_TOPICS = [
    "March Madness", "the Final Four", "NBA playoffs",
    "March Madness Champion", "brackets",
]
SEASONAL_MARKETS = [
    "March Madness Champion", "Final Four: UConn vs Duke",
    "March Madness Upset Alert", "NBA MVP 2026",
    "Lakers Playoff Seed", "Celtics vs Nuggets Finals",
]
SEASONAL_HOOK_KEYWORDS = [
    "march madness", "bracket", "upset", "final four",
    "12-seed", "tournament", "tip-off",
]

# Track used items per batch to avoid repeats
_used_hooks: list[int] = []
_used_bots: list[str] = []


def reset_batch_tracking() -> None:
    """Reset tracking for a new batch of reels."""
    global _used_hooks, _used_bots
    _used_hooks = []
    _used_bots = []


def _is_seasonal_hook(hook_entry: dict) -> bool:
    """Check if a hook matches the current seasonal bias."""
    hook_lower = hook_entry["hook"].lower()
    return any(kw in hook_lower for kw in SEASONAL_HOOK_KEYWORDS)


def _pick_unique_hook(prefer_seasonal: bool = False) -> dict:
    """Pick a hook that hasn't been used yet in this batch.

    If prefer_seasonal is True (40% chance by default), prioritize
    hooks matching the current seasonal keywords.
    """
    available = [i for i in range(len(MEME_HOOKS)) if i not in _used_hooks]
    if not available:
        _used_hooks.clear()
        available = list(range(len(MEME_HOOKS)))

    # 40% chance to pick a seasonal hook if available
    use_seasonal = prefer_seasonal or random.random() < 0.4
    if use_seasonal:
        seasonal = [i for i in available if _is_seasonal_hook(MEME_HOOKS[i])]
        if seasonal:
            idx = random.choice(seasonal)
            _used_hooks.append(idx)
            return MEME_HOOKS[idx]

    idx = random.choice(available)
    _used_hooks.append(idx)
    return MEME_HOOKS[idx]


def _pick_unique_bot() -> str:
    """Pick a bot name that hasn't been used yet in this batch."""
    available = [b for b in BOT_NAMES if b not in _used_bots]
    if not available:
        _used_bots.clear()
        available = list(BOT_NAMES)
    bot = random.choice(available)
    _used_bots.append(bot)
    return bot


def random_win_rate() -> float:
    """Generate a random win rate between 68.0% and 93.0%.

    Weighted toward the 75-88% sweet spot for believability.
    """
    if random.random() < 0.7:
        return round(random.uniform(75.0, 88.0), 1)
    return round(random.uniform(68.0, 93.0), 1)


def random_pnl() -> int:
    """Generate a random total P&L between $1,200 and $14,000.

    Weighted toward $2K-$8K for credibility. Avoids suspiciously
    low ($800) or suspiciously high ($18K) numbers.
    """
    if random.random() < 0.7:
        return random.randint(2000, 8000)
    return random.randint(1200, 14000)


def random_trade_count() -> int:
    """Generate a random trade count between 40 and 890."""
    return random.randint(40, 890)


def random_bet_amount() -> int:
    """Generate a random bet amount between $1,000 and $12,000."""
    return random.randint(1, 12) * 1000


def random_kalshi_cost() -> float:
    """Generate a random Kalshi cost between $200 and $5,000."""
    return round(random.uniform(200, 5000), 2)


def random_kalshi_payout(cost: float) -> float:
    """Generate a random Kalshi payout (always a win)."""
    return round(cost * random.uniform(1.5, 4.0), 2)


def random_yes_price() -> int:
    """Generate a random Yes price between 8 and 85 cents."""
    return random.randint(8, 85)


def random_march_date() -> str:
    """Generate a random date in March 2026 with time between 8am-8pm."""
    day = random.randint(1, 31)
    hour = random.randint(8, 20)
    minute = random.randint(0, 59)
    dt = datetime(2026, 3, day, hour, minute)
    return dt.strftime("%b %d, %Y %I:%M %p")


def _seasonal_choice(pool: list, seasonal_pool: list) -> str:
    """Pick from seasonal pool 40% of the time if available, else random."""
    if seasonal_pool and random.random() < 0.4:
        matches = [x for x in pool if x in seasonal_pool]
        if matches:
            return random.choice(matches)
    return random.choice(pool)


def generate_meme_reel_data() -> dict:
    """Generate all randomized data for a meme-format reel."""
    hook_entry = _pick_unique_hook()
    topic = _seasonal_choice(TOPICS, SEASONAL_TOPICS)
    market = _seasonal_choice(MARKET_NAMES, SEASONAL_MARKETS)
    amount = f"${random_bet_amount():,}"
    bot_name = _pick_unique_bot()
    strategy = random.choice(STRATEGIES)
    win_rate = random_win_rate()
    total_pnl = random_pnl()
    trades = random_trade_count()
    cost = random_kalshi_cost()
    payout = random_kalshi_payout(cost)

    hook_text = hook_entry["hook"].format(topic=topic, market=market, amount=amount)
    sub_text = hook_entry["sub"].format(topic=topic) if hook_entry["sub"] else None
    meme_top = hook_entry["meme_top"].format(topic=topic)
    meme_bottom = hook_entry["meme_bottom"]
    meme_template = random.choice(hook_entry["templates"])

    return {
        "format": "meme",
        "hook_text": hook_text,
        "sub_text": sub_text,
        "meme_template": meme_template,
        "meme_top": meme_top,
        "meme_bottom": meme_bottom,
        "market": market,
        "bot_name": bot_name,
        "strategy": strategy,
        "win_rate": win_rate,
        "total_pnl": total_pnl,
        "trades": trades,
        "cost": cost,
        "payout": payout,
        "pick": random.choice(PICKS),
        "date": random_march_date(),
    }


def generate_market_reel_data() -> dict:
    """Generate all randomized data for a market-card-format reel."""
    hook_entry = _pick_unique_hook()
    topic = random.choice(TOPICS)
    market_name = random.choice(MARKET_NAMES)
    market_question = random.choice(MARKET_QUESTIONS)
    amount = f"${random_bet_amount():,}"
    bot_name = _pick_unique_bot()
    strategy = random.choice(STRATEGIES)
    win_rate = random_win_rate()
    total_pnl = random_pnl()
    trades = random_trade_count()
    yes_price = random_yes_price()
    no_price = 100 - yes_price
    cost = random_kalshi_cost()
    payout = random_kalshi_payout(cost)
    pick = random.choice(PICKS)

    hook_text = hook_entry["hook"].format(topic=topic, market=market_name, amount=amount)
    sub_text = hook_entry["sub"].format(topic=topic) if hook_entry["sub"] else None

    return {
        "format": "market",
        "hook_text": hook_text,
        "sub_text": sub_text,
        "meme_template": random.choice(hook_entry["templates"]),
        "meme_top": hook_entry["meme_top"].format(topic=topic),
        "meme_bottom": hook_entry["meme_bottom"],
        "market": market_name,
        "market_question": market_question,
        "yes_price": yes_price,
        "no_price": no_price,
        "cost": cost,
        "payout": payout,
        "pick": pick,
        "bot_name": bot_name,
        "strategy": strategy,
        "win_rate": win_rate,
        "total_pnl": total_pnl,
        "trades": trades,
        "date": random_march_date(),
    }


def generate_leaderboard_reel_data() -> dict:
    """Generate all randomized data for a leaderboard-format reel."""
    available_bots = [b for b in BOT_NAMES if b not in _used_bots]
    if len(available_bots) < LEADERBOARD_SIZE:
        available_bots = list(BOT_NAMES)
    bots = random.sample(available_bots, LEADERBOARD_SIZE)
    pnls = sorted([random_pnl() for _ in range(LEADERBOARD_SIZE)], reverse=True)
    win_rates = [random_win_rate() for _ in range(LEADERBOARD_SIZE)]

    entries = []
    for i in range(LEADERBOARD_SIZE):
        entries.append({
            "rank": i + 1,
            "bot_name": bots[i],
            "pnl": pnls[i],
            "win_rate": win_rates[i],
        })

    hook_text = random.choice(LEADERBOARD_HOOKS)

    return {
        "format": "leaderboard",
        "hook_text": hook_text,
        "sub_text": None,
        "meme_template": "leaderboard",
        "meme_top": "",
        "meme_bottom": "",
        "market": "Leaderboard",
        "bot_name": entries[0]["bot_name"],
        "strategy": "Various",
        "win_rate": entries[0]["win_rate"],
        "total_pnl": entries[0]["pnl"],
        "trades": random_trade_count(),
        "entries": entries,
    }


def generate_reel_data(fmt: str) -> dict:
    """Generate reel data for the specified format."""
    if fmt == "meme":
        return generate_meme_reel_data()
    elif fmt == "market":
        return generate_market_reel_data()
    elif fmt == "leaderboard":
        return generate_leaderboard_reel_data()
    elif fmt == "mix":
        return generate_reel_data(random.choice(["meme", "market", "leaderboard"]))
    else:
        return generate_meme_reel_data()


