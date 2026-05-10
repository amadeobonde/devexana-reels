"""Real March Madness 2026 game data + contract price simulation.

Actual first-round results from the 2026 NCAA tournament.
Contract prices simulate Kalshi-style prediction market pricing.

Sources:
- NCAA.com tournament bracket
- ESPN/CBS Sports first-round recaps
"""

import random
from datetime import datetime

# === FIRST ROUND RESULTS — REAL 2026 NCAA TOURNAMENT ===
# Thursday March 19 + Friday March 20

ROUND_1_RESULTS = [
    # === THURSDAY MARCH 19 ===
    {
        "winner": "Duke", "winner_seed": 1, "loser": "Siena", "loser_seed": 16,
        "score": "71-65", "upset": False, "round": "R64",
        "narrative": "Siena led by 11 at half — largest 16-over-1 halftime lead ever",
        "game_date": "Mar 19, 2026", "game_end_hour": 19, "game_end_min": 15,
    },
    {
        "winner": "VCU", "winner_seed": 11, "loser": "North Carolina", "loser_seed": 6,
        "score": "82-78 OT", "upset": True, "round": "R64",
        "narrative": "UNC led 56-37 with 14 min left, VCU stormed back",
        "game_date": "Mar 19, 2026", "game_end_hour": 21, "game_end_min": 47,
    },
    {
        "winner": "High Point", "winner_seed": 12, "loser": "Wisconsin", "loser_seed": 5,
        "score": "83-82", "upset": True, "round": "R64",
        "narrative": "Chase Johnston game-winning layup, program's first tourney win",
        "game_date": "Mar 19, 2026", "game_end_hour": 16, "game_end_min": 33,
    },
    {
        "winner": "Texas", "winner_seed": 11, "loser": "BYU", "loser_seed": 6,
        "score": "79-71", "upset": True, "round": "R64",
        "narrative": "ended AJ Dybantsa's only NCAA tournament game",
        "game_date": "Mar 19, 2026", "game_end_hour": 22, "game_end_min": 5,
    },
    {
        "winner": "Michigan State", "winner_seed": 3, "loser": "North Dakota State", "loser_seed": 14,
        "score": "92-67", "upset": False, "round": "R64",
        "narrative": "Izzo in March form, blowout",
        "game_date": "Mar 19, 2026", "game_end_hour": 14, "game_end_min": 50,
    },
    {
        "winner": "Louisville", "winner_seed": 6, "loser": "South Florida", "loser_seed": 11,
        "score": "83-79", "upset": False, "round": "R64",
        "narrative": "close game throughout",
        "game_date": "Mar 19, 2026", "game_end_hour": 17, "game_end_min": 20,
    },
    {
        "winner": "TCU", "winner_seed": 9, "loser": "Ohio State", "loser_seed": 8,
        "score": "66-64", "upset": False, "round": "R64",
        "narrative": "basket in the final four seconds",
        "game_date": "Mar 19, 2026", "game_end_hour": 19, "game_end_min": 45,
    },
    {
        "winner": "Nebraska", "winner_seed": 4, "loser": "Troy", "loser_seed": 13,
        "score": "76-47", "upset": False, "round": "R64",
        "narrative": "first NCAA tournament win in program history",
        "game_date": "Mar 19, 2026", "game_end_hour": 15, "game_end_min": 10,
    },
    {
        "winner": "Vanderbilt", "winner_seed": 5, "loser": "McNeese", "loser_seed": 12,
        "score": "78-68", "upset": False, "round": "R64",
        "narrative": "comfortable second half",
        "game_date": "Mar 19, 2026", "game_end_hour": 21, "game_end_min": 30,
    },
    {
        "winner": "Texas A&M", "winner_seed": 10, "loser": "Saint Mary's", "loser_seed": 7,
        "score": "63-50", "upset": True, "round": "R64",
        "narrative": "defensive battle, Aggies shut it down",
        "game_date": "Mar 19, 2026", "game_end_hour": 18, "game_end_min": 10,
    },
    {
        "winner": "Illinois", "winner_seed": 3, "loser": "Pennsylvania", "loser_seed": 14,
        "score": "105-70", "upset": False, "round": "R64",
        "narrative": "biggest blowout of round one",
        "game_date": "Mar 19, 2026", "game_end_hour": 16, "game_end_min": 45,
    },
    {
        "winner": "Houston", "winner_seed": 2, "loser": "Idaho", "loser_seed": 15,
        "score": "78-47", "upset": False, "round": "R64",
        "narrative": "suffocating Cougar defense",
        "game_date": "Mar 19, 2026", "game_end_hour": 20, "game_end_min": 50,
    },
    {
        "winner": "Arkansas", "winner_seed": 4, "loser": "Hawai'i", "loser_seed": 13,
        "score": "97-78", "upset": False, "round": "R64",
        "narrative": "Hogs lit it up from three",
        "game_date": "Mar 19, 2026", "game_end_hour": 22, "game_end_min": 20,
    },
    {
        "winner": "Gonzaga", "winner_seed": 3, "loser": "Kennesaw State", "loser_seed": 14,
        "score": "73-64", "upset": False, "round": "R64",
        "narrative": "classic Zag shooting night",
        "game_date": "Mar 19, 2026", "game_end_hour": 23, "game_end_min": 5,
    },
    {
        "winner": "Michigan", "winner_seed": 1, "loser": "Howard", "loser_seed": 16,
        "score": "101-80", "upset": False, "round": "R64",
        "narrative": "Wolverines scored 100+ in the tournament",
        "game_date": "Mar 19, 2026", "game_end_hour": 14, "game_end_min": 30,
    },
    {
        "winner": "Saint Louis", "winner_seed": 9, "loser": "Georgia", "loser_seed": 8,
        "score": "102-77", "upset": False, "round": "R64",
        "narrative": "Billikens exploded for 102",
        "game_date": "Mar 19, 2026", "game_end_hour": 20, "game_end_min": 15,
    },

    # === FRIDAY MARCH 20 ===
    {
        "winner": "Florida", "winner_seed": 1, "loser": "Prairie View A&M", "loser_seed": 16,
        "score": "114-55", "upset": False, "round": "R64",
        "narrative": "59-point blowout, most lopsided game of the tournament",
        "game_date": "Mar 20, 2026", "game_end_hour": 15, "game_end_min": 55,
    },
    {
        "winner": "Arizona", "winner_seed": 1, "loser": "Long Island", "loser_seed": 16,
        "score": "92-58", "upset": False, "round": "R64",
        "narrative": "dominant start to tournament run",
        "game_date": "Mar 20, 2026", "game_end_hour": 21, "game_end_min": 30,
    },
    {
        "winner": "Kentucky", "winner_seed": 7, "loser": "Santa Clara", "loser_seed": 10,
        "score": "89-84 OT", "upset": False, "round": "R64",
        "narrative": "Kentucky survives OT thriller",
        "game_date": "Mar 20, 2026", "game_end_hour": 17, "game_end_min": 22,
    },
    {
        "winner": "Iowa", "winner_seed": 9, "loser": "Clemson", "loser_seed": 8,
        "score": "67-61", "upset": False, "round": "R64",
        "narrative": "Hawkeyes grind it out",
        "game_date": "Mar 20, 2026", "game_end_hour": 14, "game_end_min": 41,
    },
    {
        "winner": "Texas Tech", "winner_seed": 5, "loser": "Akron", "loser_seed": 12,
        "score": "91-71", "upset": False, "round": "R64",
        "narrative": "Red Raiders cruise",
        "game_date": "Mar 20, 2026", "game_end_hour": 19, "game_end_min": 50,
    },
    {
        "winner": "Alabama", "winner_seed": 4, "loser": "Hofstra", "loser_seed": 13,
        "score": "87-69", "upset": False, "round": "R64",
        "narrative": "Tide rolled early",
        "game_date": "Mar 20, 2026", "game_end_hour": 22, "game_end_min": 10,
    },
    {
        "winner": "Iowa State", "winner_seed": 2, "loser": "Tennessee State", "loser_seed": 15,
        "score": "108-74", "upset": False, "round": "R64",
        "narrative": "Cyclones poured it on",
        "game_date": "Mar 20, 2026", "game_end_hour": 16, "game_end_min": 20,
    },
    {
        "winner": "St. John's", "winner_seed": 5, "loser": "Northern Iowa", "loser_seed": 12,
        "score": "79-53", "upset": False, "round": "R64",
        "narrative": "Red Storm dominant, back in the tourney",
        "game_date": "Mar 20, 2026", "game_end_hour": 20, "game_end_min": 35,
    },
    {
        "winner": "Kansas", "winner_seed": 4, "loser": "Cal Baptist", "loser_seed": 13,
        "score": "68-60", "upset": False, "round": "R64",
        "narrative": "Jayhawks survived a scare",
        "game_date": "Mar 20, 2026", "game_end_hour": 18, "game_end_min": 45,
    },
    {
        "winner": "Oregon", "winner_seed": 5, "loser": "Liberty", "loser_seed": 12,
        "score": "81-52", "upset": False, "round": "R64",
        "narrative": "Ducks blew it open in the second half",
        "game_date": "Mar 20, 2026", "game_end_hour": 15, "game_end_min": 15,
    },
    {
        "winner": "Miami", "winner_seed": 7, "loser": "Missouri", "loser_seed": 10,
        "score": "80-66", "upset": False, "round": "R64",
        "narrative": "Hurricanes took control early",
        "game_date": "Mar 20, 2026", "game_end_hour": 21, "game_end_min": 5,
    },
    {
        "winner": "UCLA", "winner_seed": 7, "loser": "UCF", "loser_seed": 10,
        "score": "75-71", "upset": False, "round": "R64",
        "narrative": "Bruins held on in a tight finish",
        "game_date": "Mar 20, 2026", "game_end_hour": 23, "game_end_min": 15,
    },
    {
        "winner": "Purdue", "winner_seed": 2, "loser": "Queens", "loser_seed": 15,
        "score": "104-71", "upset": False, "round": "R64",
        "narrative": "Boilermakers broke 100",
        "game_date": "Mar 20, 2026", "game_end_hour": 14, "game_end_min": 50,
    },
    {
        "winner": "UConn", "winner_seed": 2, "loser": "Furman", "loser_seed": 15,
        "score": "82-71", "upset": False, "round": "R64",
        "narrative": "Huskies controlled throughout",
        "game_date": "Mar 20, 2026", "game_end_hour": 17, "game_end_min": 40,
    },
]

# === CHAMPIONSHIP ODDS (entering second round) ===
CHAMPIONSHIP_ODDS = [
    {"team": "Duke", "odds": "+350", "previous": "+380", "trend": "rising"},
    {"team": "Arizona", "odds": "+400", "previous": "+420", "trend": "rising"},
    {"team": "Florida", "odds": "+450", "previous": "+500", "trend": "rising"},
    {"team": "Michigan", "odds": "+500", "previous": "+550", "trend": "rising"},
    {"team": "Houston", "odds": "+700", "previous": "+650", "trend": "dropping"},
    {"team": "Purdue", "odds": "+800", "previous": "+900", "trend": "rising"},
    {"team": "Iowa State", "odds": "+1000", "previous": "+1100", "trend": "rising"},
    {"team": "UConn", "odds": "+1200", "previous": "+1000", "trend": "dropping"},
    {"team": "Illinois", "odds": "+1500", "previous": "+1800", "trend": "rising"},
    {"team": "Michigan State", "odds": "+2000", "previous": "+1600", "trend": "dropping"},
]


def get_all_results() -> list[dict]:
    """Get all game results across all rounds."""
    return list(ROUND_1_RESULTS)


def get_upsets() -> list[dict]:
    """Get only upset results."""
    return [g for g in get_all_results() if g.get("upset")]


def generate_contract_prices(game: dict) -> dict:
    """Simulate Kalshi-style contract prices based on seed differential.

    Underdog buy: 8-20 cents, Favorite buy: 60-85 cents.
    All sell at ~97 cents (settled win).

    Returns dict with buy_price, sell_price, cost, payout, profit, date.
    """
    is_upset = game.get("upset", False)

    if is_upset:
        # Underdog won — bot bought cheap, sold high
        buy_price = random.randint(8, 20)
        contracts = random.randint(10, 50)
    else:
        # Favorite won — bot bought at moderate price
        buy_price = random.randint(55, 82)
        contracts = random.randint(5, 25)

    sell_price = random.randint(95, 99)
    cost = round(buy_price * contracts / 100, 2)
    payout = round(sell_price * contracts / 100, 2)
    profit = round(payout - cost, 2)

    # Use realistic game date/time — bot buys 30-90 min before game ends
    game_date = game.get("game_date", "Mar 19, 2026")
    end_hour = game.get("game_end_hour", 19)
    end_min = game.get("game_end_min", 30)

    buy_offset = random.randint(30, 90)
    buy_hour = end_hour
    buy_min = end_min - buy_offset
    while buy_min < 0:
        buy_min += 60
        buy_hour -= 1

    am_pm = "pm" if buy_hour >= 12 else "am"
    display_hour = buy_hour % 12
    if display_hour == 0:
        display_hour = 12
    date_str = f"{game_date}, {display_hour}:{buy_min:02d}{am_pm}"

    return {
        "buy_price": buy_price,
        "sell_price": sell_price,
        "contracts": contracts,
        "cost": cost,
        "payout": payout,
        "profit": profit,
        "date": date_str,
    }
