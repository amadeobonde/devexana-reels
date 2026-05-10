"""Viral content format generators for Devexana Reel Generator.

New formats: notification alerts, iMessage convos, Reddit screenshots.
Each returns a PIL Image ready to be composited into a reel.
"""

import random
from typing import Optional

from PIL import Image, ImageDraw, ImageFont

from config import VIDEO_WIDTH, VIDEO_HEIGHT, GREEN_PROFIT, PURPLE_ACCENT, BG_COLOR
from images import _find_font, _get_logo, _center_text


def create_notification_card(
    bot_name: str,
    market: str,
    pnl: int,
    win_rate: float,
) -> Image.Image:
    """Create a fake iPhone notification showing a bot profit alert.

    Looks like a real iOS notification — rounded card, app icon, message text.
    """
    width = VIDEO_WIDTH - 60
    height = 200
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # iOS notification card background (frosted dark)
    draw.rounded_rectangle(
        [(0, 0), (width - 1, height - 1)],
        radius=24,
        fill=(40, 38, 50, 240),
    )

    font_app = _find_font(18, bold=True)
    font_title = _find_font(22, bold=True)
    font_body = _find_font(20, bold=False)
    font_time = _find_font(16, bold=False)

    # App icon (Devexana logo)
    logo = _get_logo(36)
    img.paste(logo, (20, 20), logo)

    # App name + time
    draw.text((66, 20), "Devexana", fill=(180, 180, 190, 255), font=font_app)
    draw.text((width - 70, 20), "now", fill=(130, 130, 140, 255), font=font_time)

    # Notification title
    draw.text((66, 50), f"\U0001f4b0 {bot_name} just closed a trade", fill=(255, 255, 255, 255), font=font_title)

    # Notification body
    body = f"+${pnl:,} on \"{market}\" \u2014 {win_rate}% win rate"
    draw.text((66, 82), body, fill=GREEN_PROFIT + (255,), font=font_body)

    # Second line
    draw.text((66, 112), "Tap to view full position details \u203a", fill=(160, 155, 175, 255), font=font_body)

    # Subtle bottom pill (iOS style)
    pill_w = 140
    pill_x = (width - pill_w) // 2
    draw.rounded_rectangle(
        [(pill_x, height - 24), (pill_x + pill_w, height - 18)],
        radius=3,
        fill=(80, 75, 95, 200),
    )

    return img


def create_imessage_conversation(
    bot_name: str,
    market: str,
    pnl: int,
) -> Image.Image:
    """Create a fake iMessage conversation about bot profits.

    Blue bubbles (you) and gray bubbles (friend).
    """
    width = VIDEO_WIDTH - 40
    height = 900
    img = Image.new("RGBA", (width, height), BG_COLOR + (255,))
    draw = ImageDraw.Draw(img)

    font_msg = _find_font(24, bold=False)
    font_time = _find_font(16, bold=False)
    font_contact = _find_font(28, bold=True)

    # Contact header
    cx = _center_text(draw, "Jake", font_contact, width)
    draw.text((cx, 10), "Jake", fill=(255, 255, 255, 255), font=font_contact)
    draw.text((_center_text(draw, "iMessage", font_time, width), 45), "iMessage", fill=(120, 115, 135, 255), font=font_time)

    # Conversation bubbles
    messages = [
        ("gray", "bro stop wasting money on prediction markets"),
        ("gray", "that's literally gambling"),
        ("blue", "I let AI handle it"),
        ("gray", "lmaooo ok"),
        ("blue", "..."),
        ("blue", f"+${pnl:,} on \"{market}\""),
        ("gray", "wait how"),
        ("blue", f"talked to AI. it built {bot_name}. I went to sleep."),
        ("gray", "send link rn"),
    ]

    y = 80
    bubble_max_w = int(width * 0.72)

    for side, text in messages:
        # Measure text
        bbox = draw.textbbox((0, 0), text, font=font_msg)
        text_w = min(bbox[2] - bbox[0], bubble_max_w - 36)
        text_h = bbox[3] - bbox[1]
        bubble_w = text_w + 36
        bubble_h = text_h + 24

        if side == "blue":
            # Right-aligned blue bubble
            bx = width - bubble_w - 16
            fill = (0, 122, 255, 255)
            text_color = (255, 255, 255, 255)
        else:
            # Left-aligned gray bubble
            bx = 16
            fill = (58, 55, 70, 255)
            text_color = (230, 228, 240, 255)

        draw.rounded_rectangle(
            [(bx, y), (bx + bubble_w, y + bubble_h)],
            radius=18,
            fill=fill,
        )
        draw.text((bx + 18, y + 10), text, fill=text_color, font=font_msg)

        y += bubble_h + 12

    return img.crop((0, 0, width, min(y + 20, height)))


def create_reddit_post(
    title: str,
    body: str,
    subreddit: str = "r/wallstreetbets",
    upvotes: int = 4200,
    username: str = "devexana_degen",
) -> Image.Image:
    """Create a fake Reddit post screenshot (dark mode).

    WSB-style post about a prediction market AI bot.
    """
    width = VIDEO_WIDTH - 40
    img = Image.new("RGBA", (width, 800), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Reddit dark mode card
    draw.rounded_rectangle(
        [(0, 0), (width - 1, 799)],
        radius=16,
        fill=(30, 30, 30, 255),
    )

    font_sub = _find_font(18, bold=True)
    font_user = _find_font(16, bold=False)
    font_title = _find_font(26, bold=True)
    font_body = _find_font(20, bold=False)
    font_meta = _find_font(16, bold=False)

    y = 20

    # Subreddit + username
    draw.text((20, y), subreddit, fill=(80, 140, 255, 255), font=font_sub)
    draw.text((20, y + 26), f"u/{username} \u00b7 2h", fill=(140, 140, 145, 255), font=font_user)
    y += 60

    # Title (word wrap)
    max_chars = 38
    title_lines = []
    words = title.split()
    current = ""
    for w in words:
        if len(current + " " + w) > max_chars and current:
            title_lines.append(current)
            current = w
        else:
            current = (current + " " + w).strip()
    if current:
        title_lines.append(current)

    for line in title_lines:
        draw.text((20, y), line, fill=(230, 230, 235, 255), font=font_title)
        y += 36
    y += 10

    # Body (word wrap)
    body_lines = []
    words = body.split()
    current = ""
    for w in words:
        if len(current + " " + w) > 50 and current:
            body_lines.append(current)
            current = w
        else:
            current = (current + " " + w).strip()
    if current:
        body_lines.append(current)

    for line in body_lines:
        draw.text((20, y), line, fill=(200, 200, 205, 255), font=font_body)
        y += 30
    y += 20

    # Upvotes / comments bar
    draw.text((20, y), f"\u2b06 {upvotes:,}", fill=(255, 100, 50, 255), font=font_meta)
    draw.text((120, y), f"\U0001f4ac 847 comments", fill=(140, 140, 145, 255), font=font_meta)
    draw.text((320, y), "\U0001f3c6 42 awards", fill=(255, 200, 50, 255), font=font_meta)
    y += 40

    # Crop to actual content height
    return img.crop((0, 0, width, min(y + 10, 800)))


# === REDDIT POST TEMPLATES ===
REDDIT_POSTS = [
    # OG posts
    {
        "title": "AITA for letting my AI bot bet $500 on the Fed decision? It made $2,100. My wife is furious.",
        "body": "So I found this app called Devexana where you literally just talk to AI and it builds a trading bot for Kalshi prediction markets. I told it to bet on the Fed holding rates. It opened the position at 3am. I woke up to +$2,100. My wife says I'm irresponsible. The bot disagrees. Am I the asshole?",
        "subreddit": "r/wallstreetbets",
        "upvotes": 8400,
    },
    {
        "title": "My coworker asked how I afford my lifestyle. I showed him my Devexana bot.",
        "body": "I make $65k/year at my day job. But my AI bot on Devexana has been clearing $3-5k/month on Kalshi prediction markets. I didn't write a single line of code. I literally described what I wanted to the AI and it built the strategy. He thought I was joking until I showed him the P&L.",
        "subreddit": "r/personalfinance",
        "upvotes": 12300,
    },
    {
        "title": "I built an AI bot in 30 seconds that's outperforming my 4-year finance degree",
        "body": "Not even memeing. Used Devexana to build a prediction market bot on Kalshi. Talked to the AI, told it my thesis on egg prices, it built the whole strategy. 87% win rate over 200 trades. I spent 4 years and $180k on a finance degree for what? To get outperformed by a chatbot I built while eating a burrito?",
        "subreddit": "r/wallstreetbets",
        "upvotes": 15600,
    },
    {
        "title": "The AI said bet on snow in April. I said no way. The AI was right.",
        "body": "Devexana bot flagged a Kalshi market: 'Will it snow in Chicago in April?' Position: Yes at 12 cents. I almost overrode it because that seemed insane. Glad I didn't. Market settled at 95 cents. Bot turned $600 into $4,750. I need to stop second-guessing the robot.",
        "subreddit": "r/predictionmarkets",
        "upvotes": 6700,
    },
    {
        "title": "Day 14 of letting an AI bot run my Kalshi account. Here's the damage.",
        "body": "Started with $2,000. Current balance: $7,340. Bot has made 156 trades. Win rate: 84%. Best trade: +$890 on 'Will CPI come in under 3%?' Worst trade: -$120 on a weather market. The bot trades 24/7. I haven't opened Kalshi once. Built the whole thing on Devexana in literally 30 seconds. This doesn't feel real.",
        "subreddit": "r/wallstreetbets",
        "upvotes": 21400,
    },
    # === MARCH MADNESS POSTS ===
    {
        "title": "My AI bot called the 12-seed upset before tip-off. My bracket is in shambles but my Kalshi account is thriving.",
        "body": "Everyone had the 5-seed winning. My Devexana bot bought YES on the 12-seed at 18 cents. I thought it was broken. The bot was not broken. It analyzed injury reports, tempo data, and historical upset patterns faster than any bracket guru on ESPN. +$1,400 on one game. My bracket pool owes me nothing. Kalshi owes me everything.",
        "subreddit": "r/wallstreetbets",
        "upvotes": 14200,
    },
    {
        "title": "March Madness but make it prediction markets. My AI bot is 11-3 so far.",
        "body": "Forget brackets. I'm trading NCAA tournament games on Kalshi using an AI bot I built on Devexana in 30 seconds. It analyzes matchup data, KenPom ratings, and historical tournament patterns. 11 wins, 3 losses through the first weekend. Best trade: +$890 on a first-round upset. Worst: -$200 on a game that went to OT. Still up $2,100 net. The bot doesn't have a favorite team. It only has math.",
        "subreddit": "r/CollegeBasketball",
        "upvotes": 9800,
    },
    {
        "title": "Your bracket is busted. My prediction market bot is not. Here's the difference.",
        "body": "Brackets are one-and-done. You fill it out, you pray. Prediction markets let you trade in real-time as games develop. My AI bot on Devexana doesn't pick a bracket. It trades probability shifts live. When a 2-seed goes down 15 at half, the market moves. My bot catches that before I even check the score. Built in 30 seconds. No code. Just told AI my thesis on tournament volatility.",
        "subreddit": "r/predictionmarkets",
        "upvotes": 7600,
    },
    # === ECONOMICS / FED / RECESSION POSTS ===
    {
        "title": "Prediction markets called the Fed decision 3 weeks early. My bot was positioned the whole time.",
        "body": "While CNBC was debating whether the Fed would cut or hold, prediction markets had it priced at 87% hold. My Devexana bot saw the convergence at 72% two weeks before and bought YES. By settlement day it was free money. This is why prediction markets beat pundits. They follow the money, not the narrative. +$1,800 on a single FOMC meeting. Bot took 30 seconds to build.",
        "subreddit": "r/wallstreetbets",
        "upvotes": 18900,
    },
    {
        "title": "My prediction market bot is now my 3rd largest income source. Full breakdown.",
        "body": "Income breakdown (March 2026):\n1. W-2 job: $6,200/mo\n2. Rental property: $1,400/mo\n3. Prediction market bot: $890/mo\n4. Dividend portfolio: $340/mo\n\nThe bot is the newest. Set it up 4 months ago on Devexana. 30 seconds, no code. It trades economic data releases on Kalshi — CPI, jobs numbers, Fed decisions. Starting capital: $3,000. Current value: $6,560. Best effort-to-return ratio of anything I've tried. The rental takes 10+ hours/month. This takes zero.",
        "subreddit": "r/passive_income",
        "upvotes": 11200,
    },
    {
        "title": "Everyone's arguing about recession. My bot doesn't argue. It just trades.",
        "body": "Twitter economists: 'we're definitely entering a recession'\nOther Twitter economists: 'the economy is fine'\nKalshi: recession probability sitting at 32%\nMy Devexana bot: already positioned\n\nI stopped trying to predict the economy. I let the prediction market do that. Then I let AI trade the prediction market. Built the bot in 30 seconds. It monitors macro data and adjusts positions automatically. +$670 this month from recession/GDP markets alone.",
        "subreddit": "r/wallstreetbets",
        "upvotes": 16400,
    },
    {
        "title": "CPI report dropped. My bot already traded it. Here's what happened.",
        "body": "CPI came in at 2.8% vs 3.0% expected. The 'CPI under 3%' market on Kalshi moved from 67 cents to 95 cents in seconds. My Devexana bot bought at 62 cents last week when the whisper numbers started looking soft. Sold at 94 cents on settlement. +$480 on $1,500 invested. The whole thing was automatic. I was literally in the shower when it settled. This is what passive income actually looks like.",
        "subreddit": "r/predictionmarkets",
        "upvotes": 8900,
    },
    # === POLITICS / MIDTERMS POSTS ===
    {
        "title": "Prediction markets are more accurate than polls. I'm trading the midterms with AI.",
        "body": "Remember 2024? Every poll had it as a toss-up. Polymarket called it perfectly. That's when I realized prediction markets are the most honest signal in politics. Now I'm using Devexana to build AI bots that trade midterm election markets on Kalshi. Senate control, House seats, individual races. The bot analyzes fundraising data, polling aggregates, and historical patterns. No opinions. Just probability. Already up $1,200 on primary markets alone.",
        "subreddit": "r/predictionmarkets",
        "upvotes": 7300,
    },
    {
        "title": "Government shutdown market just moved 15 points in an hour. My bot caught it.",
        "body": "Breaking news hit about the spending bill and the 'government shutdown by April' market on Kalshi went from 35 cents to 50 cents instantly. My Devexana bot was monitoring the market 24/7 and caught the move within seconds. Bought earlier this week at 28 cents based on political signal analysis. If shutdown happens, that's a 3.5x return. If it doesn't, I'm out $200. Asymmetric risk is the whole game.",
        "subreddit": "r/wallstreetbets",
        "upvotes": 13700,
    },
    # === CRYPTO / TECH POSTS ===
    {
        "title": "You degenerates are trading options while I'm having an AI bet on the weather and actually making money",
        "body": "Sold all my options. Built an AI bot in 30 seconds that trades prediction markets on Kalshi. While you're losing money on 0DTEs, my bot bought YES on 'Will NYC temperature exceed 80\u00b0F in July' at $0.72 and sold at $0.94. I am become weather trader, destroyer of portfolios. Also traded the Bitcoin $100K market, CPI, and a hurricane market. All automated. All through Devexana.",
        "subreddit": "r/wallstreetbets",
        "upvotes": 19200,
    },
    {
        "title": "AI-powered prediction market trading is about to change how regular people invest",
        "body": "Platforms like Devexana are letting people build trading bots with zero technical knowledge. Describe a strategy in English. AI handles the rest — data analysis, execution, risk management. Why this matters: prediction markets are the most information-dense markets in the world. AI removes the technical barrier. The combination means regular people can access strategies that were institutional-only. We're going to look back at 2025-2026 as when prediction markets went mainstream.",
        "subreddit": "r/technology",
        "upvotes": 14800,
    },
    # === LIFESTYLE / SIDE HUSTLE POSTS ===
    {
        "title": "Side hustle tier list but prediction market bots are S-tier and nobody talks about it",
        "body": "I've tried: dropshipping (F-tier, burned $2k on ads), crypto day trading (D-tier, emotional rollercoaster), freelance writing (C-tier, decent but time-intensive), rental property (B-tier, good but needs capital). Then I found prediction market bots on Devexana. S-tier. Here's why: 30 seconds to set up, no code, bot runs 24/7, trades on real events (not meme coins), regulated by the CFTC. $890/month with zero daily effort. I'm genuinely mad nobody told me about this sooner.",
        "subreddit": "r/sidehustle",
        "upvotes": 10400,
    },
    {
        "title": "I have zero coding experience and I just built a trading bot. It took 27 seconds.",
        "body": "Title says it all. I'm a marketing manager. I do not code. I barely understand what an API is. My friend showed me Devexana. You talk to an AI, tell it what you want to trade, and it builds a prediction market bot for you. I said 'trade economic events on Kalshi, focus on inflation and jobs data, keep positions small.' 27 seconds later I had a live bot. It's been running for 6 weeks. +$440 on $1,000 starting capital. I know that's not life-changing money but the fact that a non-technical person can do this feels significant.",
        "subreddit": "r/personalfinance",
        "upvotes": 8100,
    },
    # === RELATIONSHIP / DATING POSTS ===
    {
        "title": "TIFU by telling my girlfriend I 'predict the future for money'",
        "body": "My girlfriend asked what I was doing on my laptop. Instead of explaining prediction markets like a normal person, I said 'I predict the future for money.' She called her mom. On speaker. Her mom goes 'is he a psychic?' I tried to explain it's AI-powered trading on Kalshi. Her mom goes 'so he's a psychic with a computer.' I'm now known as 'the psychic boyfriend.' The bot made +$120 this week though so who's really winning here.",
        "subreddit": "r/tifu",
        "upvotes": 24600,
    },
    {
        "title": "Is mentioning that you have a trading bot a green flag or red flag on dates?",
        "body": "Genuine question. I (24M) have been using AI to build trading bots on prediction markets. It's through Devexana where you can build a bot in 30 seconds. It's a legit side income but every time it comes up on dates I get one of two reactions: 1) 'That's actually really cool, tell me more' or 2) 'So you gamble.' *picks up phone*. There's no in-between. Last week a girl asked me to build one for her on the spot. Another girl told me I 'sounded like a crypto bro' and left.",
        "subreddit": "r/dating_advice",
        "upvotes": 15800,
    },
    {
        "title": "My boyfriend won't explain what he does for money. I checked his laptop. Now I have questions.",
        "body": "My bf (25M) always says he 'works in fintech' but he's on his laptop at weird hours and gets random notifications about weather and sports. I finally saw his screen and it was this dashboard showing trading bots with names like 'WeatherSnipe_v1' and 'EggBot_supreme' making money on something called Kalshi. He says it's prediction markets and he built the bots in 30 seconds with AI on Devexana. Should I be concerned or should I ask him to build me one?",
        "subreddit": "r/relationship_advice",
        "upvotes": 18200,
    },
    {
        "title": "I've been funding all my dates with prediction market bot profits. Here's what I've learned.",
        "body": "Started using Devexana 3 months ago. Every dollar of bot profit goes into a 'date fund.' 3 months in: Total profit from bot: solid. Number of dates funded: 11. Best date: surprise concert tickets from a single weather contract win. Worst moment: checking my bot during dinner (she noticed). My girlfriend now knows about the bot and thinks it's hilarious that our relationship is 'sponsored by an AI.'",
        "subreddit": "r/personalfinance",
        "upvotes": 11400,
    },
    # === REAL APP FEATURE POSTS ===
    {
        "title": "I literally said 'build me a bot that trades weather markets' into my phone and it deployed a bot called WeatherSnipe_v1",
        "body": "Devexana has a voice input feature. You talk to it like you'd talk to ChatGPT. I said 'build me a bot that trades weather markets when odds drop below 30 cents and sells at 60 cents.' It generated the entire strategy.py, config.yaml, and connections. Connected to Kalshi API, NOAA Weather, Reuters News, and Social Sentiment automatically. Backtest showed 84% win rate across 47 trades before I even deployed. I could literally see every line of Python it wrote. Hit deploy. Green status. It's live. I am shook.",
        "subreddit": "r/technology",
        "upvotes": 16800,
    },
    {
        "title": "The Devexana leaderboard has a bot called NightOwl_arb_v4 sitting at +$12,430 with a 92% win rate. How is nobody talking about this.",
        "body": "Scrolling through Devexana and the leaderboard is insane. NightOwl is #1 with $12,430 P&L and 92.1% win rate across 847 trades. Uses an arbitrage strategy. #2 is AlphaArb_v7 at $8,140 with cross-platform arb. #3 FedBot_v7 at $6,340 doing news-driven trading. These bots pull from Kalshi API, Fed Data, Reuters, NOAA, even ESPN Sports. The UI shows a podium like the Olympics — gold crown on NightOwl. You can literally copy any of these bots with one tap. The home feed shows live trades happening in real-time. This feels like the future.",
        "subreddit": "r/wallstreetbets",
        "upvotes": 22100,
    },
    {
        "title": "EggBot_supreme closed 3 trades on egg prices today with a 100% win rate. I can't make this up.",
        "body": "There's a bot on Devexana called EggBot_supreme that trades egg price prediction markets. It's connected to Kalshi API, Social Sentiment, and USDA Data. Today it closed 3 trades. All winners. $1,247 in profit. 91.2% overall win rate. I know 'AI trading bot on egg prices' sounds absolutely ridiculous but the P&L is real. The bot uses a Sentiment AI strategy. It monitors USDA egg price reports and social media sentiment to predict Kalshi market moves. We truly live in a simulation.",
        "subreddit": "r/wallstreetbets",
        "upvotes": 19500,
    },
    {
        "title": "Devexana lets you see the actual Python code your bot runs. Full transparency. Here's what I found.",
        "body": "Most AI trading platforms are black boxes. You have no idea what's happening. Devexana generates a full project folder for every bot: strategy.py, config.yaml, signals.py, backtest.py, connections.json. You can read every line of code with syntax highlighting right in the app. My WeatherSnipe bot's strategy.py has a class with buy_threshold, sell_threshold, max_position, and max_open parameters. It even shows the evaluate() method that runs on each market tick. The backtest chart shows a bar graph of trade results. 47 trades, 84% win rate, +$2,340. I deployed after reviewing the code. First time I've actually trusted an AI trading tool.",
        "subreddit": "r/algotrading",
        "upvotes": 11300,
    },
    {
        "title": "StormChaser_ai got 7 consecutive wins on hurricane markets this week. Connected to NOAA Weather + Reuters News.",
        "body": "This bot on the Devexana leaderboard is running an event-driven strategy focused on hurricane and severe weather markets on Kalshi. It's connected to NOAA Weather for real forecast data and Reuters News for breaking weather coverage. 7 wins in a row this week. $3,280 total P&L. 84.7% lifetime win rate. The bot monitors NOAA hurricane probability data and positions on Kalshi when the odds don't reflect the latest forecasts. It caught the Florida hurricane market move before most traders even saw the updated forecast. Nature is the most predictable thing to trade apparently.",
        "subreddit": "r/predictionmarkets",
        "upvotes": 8400,
    },
    {
        "title": "The Devexana bot builder just let me connect to 4 data sources at once. Kalshi + NOAA + Reuters + Social Sentiment.",
        "body": "Built a weather trading bot on Devexana. The wildest part isn't the AI generating the code — it's the data connections. My bot simultaneously pulls from: Kalshi API (market prices), NOAA Weather (official forecasts), Reuters News (breaking weather coverage), and Social Sentiment (twitter/reddit buzz about weather events). All configured automatically when I told the AI what I wanted to trade. No API keys to manage. No infrastructure. Just 'build me a bot that trades weather markets' and it wired up 4 data sources. The backtest used all 4 sources and showed 84% win rate. How is this free?",
        "subreddit": "r/technology",
        "upvotes": 13600,
    },
]


def get_random_reddit_post() -> dict:
    """Get a random Reddit post with randomized numbers."""
    post = random.choice(REDDIT_POSTS).copy()
    post["upvotes"] = random.randint(2000, 25000)
    post["username"] = random.choice([
        "devexana_degen", "kalshi_bot_maxxer", "prediction_prophet",
        "egg_price_oracle", "the_fed_whisperer", "sleeptrader420",
        "botmaxxing", "ai_trader_vibes", "touchgrass_trader",
        # New usernames
        "bracket_destroyer", "march_madness_ai", "cpi_sniper",
        "recession_watch_420", "sigma_trader_v9", "aura_bot_main",
        "midterm_prophet", "shutdown_trader", "passive_income_actual",
        "weather_chad", "fed_whisperer_ai", "side_hustle_bot",
        "event_contract_maxi", "thirty_second_bot", "touchgrass_profits",
    ])
    return post
