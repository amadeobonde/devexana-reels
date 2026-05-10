"""Pixel-perfect iMessage and Reddit screenshot generators using Playwright.

iMessage: renders progressive screenshots (1 msg, 2 msgs, 3 msgs...) for animation.
Reddit: renders full post screenshot.
"""

import json
import logging
import os
import random
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

TEMPLATES_DIR = Path(__file__).parent / "templates"

FUNNY_CONTACTS = [
    # Celebs & influencers (safe names only)
    "Drake", "Elon", "Jeff Bezos", "Gary Vee",
    "Logan Paul", "Zuck",
    "Warren Buffett", "Mark Cuban", "Mr. Beast",
    # Relatable archetypes
    "Your Ex", "Mom", "Dad", "The IRS", "Your Boss", "Landlord",
    "That One Friend", "Crypto Bro Chad", "Finance Major",
    "Your Uber Driver", "Gym Bro", "The Fed Chair",
    # Trending contacts
    "Your Therapist", "HR Department", "The Intern",
    "Tinder Match", "Your Accountant", "The Group Chat",
    "Coworker Kyle", "Your Professor", "Your Barber",
    "Coach Prime", "Travis Kelce", "Kai Cenat",
    # Relationship contacts
    "Babe", "Wifey", "My Girl", "Hinge Date",
    "His Girl", "Her Man", "The Situationship",
]

CONVO_TEMPLATES = [
    # === OG TEMPLATES ===
    [
        ("gray", "bro stop wasting money on prediction markets"),
        ("gray", "that's literally gambling"),
        ("blue", "I let AI handle it"),
        ("gray", "lmaooo ok"),
        ("blue", "+${pnl} on \"{market}\""),
        ("gray", "wait how"),
        ("blue", "{bot}. built in 30 seconds."),
        ("gray", "send link rn"),
    ],
    [
        ("gray", "what do you even do for money"),
        ("blue", "I built an AI bot"),
        ("gray", "that's not a real job"),
        ("blue", "it made +${pnl} this week"),
        ("gray", "..."),
        ("gray", "what bot"),
        ("blue", "{bot} on devexana"),
        ("gray", "can you build me one"),
    ],
    [
        ("gray", "you still trading manually?"),
        ("blue", "nah I let AI do it now"),
        ("gray", "AI can't trade lol"),
        ("blue", "+${pnl} screenshot"),
        ("gray", "BRO"),
        ("gray", "HOW"),
        ("blue", "devexana.com"),
        ("blue", "you're welcome"),
    ],
    [
        ("blue", "guess what"),
        ("gray", "what"),
        ("blue", "my bot just hit +${pnl}"),
        ("gray", "cap"),
        ("blue", "on \"{market}\""),
        ("gray", "while you were doing what"),
        ("blue", "sleeping lmao"),
        ("gray", "I need this immediately"),
    ],
    [
        ("gray", "yo you good? you haven't been stressed lately"),
        ("blue", "yeah my bot handles everything now"),
        ("gray", "what bot"),
        ("blue", "Devexana. AI builds the strategy"),
        ("gray", "how much it make"),
        ("blue", "+${pnl} this month"),
        ("gray", "bro WHAT"),
        ("gray", "I'm downloading this rn"),
    ],
    # === MARCH MADNESS TEMPLATES ===
    [
        ("gray", "who you got in your bracket"),
        ("blue", "I don't do brackets anymore"),
        ("gray", "???"),
        ("blue", "I trade the games on Kalshi instead"),
        ("blue", "AI bot called that 12-seed upset btw"),
        ("gray", "you're lying"),
        ("blue", "+${pnl} on one game"),
        ("gray", "my bracket is in shambles rn"),
        ("gray", "how do I get this bot"),
    ],
    [
        ("gray", "March Madness pool is $50 to enter"),
        ("blue", "nah I'm good"),
        ("gray", "you scared?"),
        ("blue", "my bot made +${pnl} trading the tournament on Kalshi"),
        ("blue", "bracket pools are cute tho"),
        ("gray", "..."),
        ("gray", "I hate you"),
        ("blue", "devexana.com"),
    ],
    [
        ("blue", "bro my bot just called an upset"),
        ("gray", "cap which game"),
        ("blue", "\"{market}\""),
        ("blue", "bought YES at 18 cents"),
        ("gray", "the 12 seed??? no way"),
        ("blue", "+${pnl}"),
        ("gray", "while I'm sitting here with a busted bracket"),
        ("gray", "I need this immediately"),
    ],
    # === SKEPTICAL FRIEND / COWORKER TEMPLATES ===
    [
        ("gray", "why are you so calm about layoffs"),
        ("blue", "because my income isn't just my salary anymore"),
        ("gray", "please don't say crypto"),
        ("blue", "no lol prediction markets"),
        ("blue", "AI bot trading on Kalshi"),
        ("blue", "set it up in 30 seconds"),
        ("gray", "and it makes money?"),
        ("blue", "+${pnl} this month"),
        ("gray", "I hate you but also teach me"),
    ],
    [
        ("gray", "bro what is this app you keep posting about"),
        ("blue", "it's an AI that trades prediction markets for you"),
        ("gray", "that sounds like a scam lol"),
        ("blue", "+${pnl} on \"{market}\""),
        ("gray", "..."),
        ("gray", "ok send me the link"),
        ("blue", "it literally took me 30 seconds to set up"),
        ("gray", "SEND THE LINK"),
    ],
    # === THE EX TEMPLATE ===
    [
        ("gray", "saw your story... what's a prediction market bot"),
        ("blue", "why are you watching my stories"),
        ("gray", "just answer the question"),
        ("blue", "AI that trades on real events for me"),
        ("blue", "like Fed decisions, sports, weather"),
        ("gray", "and it works?"),
        ("blue", "+${pnl} this month"),
        ("gray", "so this is what you've been doing instead of texting me back"),
        ("blue", "pretty much yeah"),
    ],
    # === PARENT TEMPLATES ===
    [
        ("gray", "honey what is this charge for Kalshi"),
        ("blue", "it's a prediction market mom"),
        ("gray", "like gambling??"),
        ("blue", "no mom it's regulated by the CFTC"),
        ("blue", "I have an AI that trades for me"),
        ("blue", "set it up in 30 seconds"),
        ("gray", "..."),
        ("gray", "can you set one up for your father"),
    ],
    [
        ("gray", "son I need to understand what you do for money"),
        ("blue", "I have a job AND a trading bot"),
        ("gray", "a what"),
        ("blue", "AI bot on Devexana. trades prediction markets."),
        ("blue", "+${pnl} this month"),
        ("gray", "is this legal"),
        ("blue", "CFTC regulated dad"),
        ("gray", "your mother wants one too apparently"),
    ],
    # === BOSS / WORKPLACE TEMPLATES ===
    [
        ("gray", "can you come in Saturday? we need to hit Q1 targets"),
        ("blue", "I actually can't"),
        ("gray", "more important than your career?"),
        ("blue", "+${pnl} from my AI bot this week"),
        ("blue", "so kind of yeah"),
        ("gray", "what bot"),
        ("blue", "{bot} on devexana"),
        ("gray", "can you set one up for me too"),
    ],
    # === TINDER / DATING TEMPLATE ===
    [
        ("gray", "so what do you do?"),
        ("blue", "I work in tech but I have a side thing"),
        ("gray", "onlyfans?"),
        ("blue", "lol no. AI prediction market bot"),
        ("gray", "I have no idea what that means"),
        ("blue", "built a bot in 30 seconds that trades on Kalshi"),
        ("blue", "+${pnl} last month"),
        ("gray", "ok that's either really smart or really insane"),
        ("blue", "little bit of both honestly"),
    ],
    # === GROUP CHAT TEMPLATE ===
    [
        ("gray", "who's trying to go to Vegas this weekend"),
        ("blue", "can't. saving money"),
        ("gray", "bro you literally posted a profit screenshot yesterday"),
        ("blue", "that's different. that's my AI trading bot"),
        ("gray", "your WHAT"),
        ("blue", "{bot} on devexana"),
        ("blue", "+${pnl} last week"),
        ("gray", "forget Vegas send the link"),
    ],
    # === ECONOMICS / FED TEMPLATE ===
    [
        ("gray", "you watching the Fed announcement?"),
        ("blue", "my bot already traded it"),
        ("gray", "how is that possible"),
        ("blue", "prediction markets price it in weeks early"),
        ("blue", "{bot} bought at 72 cents"),
        ("blue", "settled at 95 cents"),
        ("gray", "while we were watching CNBC??"),
        ("blue", "+${pnl}"),
        ("gray", "I need to rethink my entire life"),
    ],
    # === CRYPTO BRO CONVERSION ===
    [
        ("gray", "you still in crypto?"),
        ("blue", "switched to prediction markets"),
        ("gray", "bro crypto is the future"),
        ("blue", "my bot trades BTC markets on Kalshi actually"),
        ("blue", "but also weather, politics, economics"),
        ("blue", "+${pnl} this month. no rug pulls."),
        ("gray", "regulated you said?"),
        ("blue", "CFTC. not some random DEX."),
        ("gray", "...send the link"),
    ],
    # === RELATIONSHIP / DATING CONVOS ===
    [
        ("gray", "babe you up?"),
        ("blue", "yeah one sec"),
        ("gray", "what are you doing it's midnight"),
        ("blue", "my bot just hit on a weather contract"),
        ("gray", "your WHAT"),
        ("blue", "I built an AI trading bot on Devexana"),
        ("blue", "+${pnl} predicting tomorrow's temperature"),
        ("gray", "a ROBOT is making you money by predicting the WEATHER"),
        ("blue", "took 30 seconds to build"),
        ("gray", "...build me one"),
    ],
    [
        ("gray", "my dad wants to know what you do for work"),
        ("blue", "tell him I'm in fintech"),
        ("gray", "he wants specifics"),
        ("blue", "I use AI to trade prediction markets"),
        ("gray", "he said 'so he gambles'"),
        ("blue", "IT'S NOT GAMBLING"),
        ("blue", "it's PROBABILISTIC FORECASTING"),
        ("gray", "he said 'that's what gamblers say'"),
        ("blue", "+${pnl} this week from Fed rate markets"),
        ("gray", "he said can you build him one"),
    ],
    [
        ("gray", "we need to talk"),
        ("blue", "what's wrong"),
        ("gray", "I saw your screen last night"),
        ("gray", "you had like 15 tabs open"),
        ("blue", "oh that's just my bot dashboard"),
        ("gray", "are you day trading again"),
        ("blue", "no the bot trades FOR me"),
        ("blue", "it made +${pnl} while we were at dinner"),
        ("gray", "while we were at DINNER??"),
        ("gray", "...make me one"),
    ],
    [
        ("gray", "so what do you do?"),
        ("blue", "I build AI trading bots"),
        ("gray", "like crypto??"),
        ("blue", "no lol prediction markets"),
        ("blue", "the bot predicts real events. weather, elections, economics"),
        ("gray", "that's either really smart or really insane"),
        ("blue", "+${pnl} last month"),
        ("gray", "ok that's smart"),
        ("gray", "can this be our second date activity"),
    ],
    [
        ("gray", "babe can we talk"),
        ("blue", "yeah what's up"),
        ("gray", "I found something on your phone"),
        ("blue", "..."),
        ("gray", "why didn't you tell me you were making ${pnl}/month from a bot"),
        ("blue", "I wanted to surprise you for our anniversary"),
        ("gray", "the surprise is that a ROBOT funds our dates??"),
        ("blue", "is that... bad?"),
        ("gray", "no that's literally the hottest thing you've ever said"),
    ],
    # === REAL APP FEATURE CONVOS ===
    [
        ("gray", "how did you build a trading bot with no coding experience"),
        ("blue", "I literally talked to my phone"),
        ("gray", "what"),
        ("blue", "Devexana has voice input"),
        ("blue", "I said 'build me a bot that trades weather markets'"),
        ("blue", "it generated the whole strategy in Python"),
        ("gray", "and you can see the code?"),
        ("blue", "strategy.py, config.yaml, everything"),
        ("blue", "+${pnl} since I deployed it"),
        ("gray", "I need this app rn"),
    ],
    [
        ("gray", "what's a leaderboard bot"),
        ("blue", "Devexana ranks the top trading bots"),
        ("blue", "NightOwl_arb_v4 is #1 rn"),
        ("blue", "+$12,430 with 92% win rate"),
        ("gray", "that's insane"),
        ("blue", "you can copy any bot with one tap"),
        ("gray", "ONE TAP???"),
        ("blue", "yep. {bot} is my copy. +${pnl} so far"),
        ("gray", "downloading rn"),
    ],
    [
        ("blue", "yo check this out"),
        ("blue", "my bot connects to NOAA + Reuters + Kalshi at the same time"),
        ("gray", "what does that even mean"),
        ("blue", "it reads weather data, news, and market prices simultaneously"),
        ("blue", "then trades automatically"),
        ("gray", "while you do what"),
        ("blue", "literally anything else"),
        ("blue", "+${pnl} this month"),
        ("gray", "this is unfair"),
    ],
    [
        ("gray", "I saw that egg price bot on your phone"),
        ("blue", "EggBot_supreme"),
        ("blue", "91% win rate on egg price markets"),
        ("gray", "you're betting on EGGS???"),
        ("blue", "USDA data + social sentiment"),
        ("blue", "the bot reads egg price reports before anyone"),
        ("gray", "this is the most 2026 thing I've ever heard"),
        ("blue", "+${pnl} on eggs"),
        ("gray", "I want an egg bot"),
    ],
    [
        ("blue", "just deployed a new bot"),
        ("gray", "how long did it take"),
        ("blue", "said what I wanted into the mic"),
        ("blue", "it generated strategy.py and config.yaml"),
        ("blue", "showed me the backtest: 84% win rate"),
        ("blue", "hit deploy. done."),
        ("gray", "that's it??"),
        ("blue", "green status. it's live. trading rn."),
        ("gray", "I'm literally in the app store"),
    ],
    [
        ("gray", "what's FedBot"),
        ("blue", "FedBot_v7. #3 on the leaderboard"),
        ("blue", "trades Fed rate decisions using Reuters + Fed Data"),
        ("blue", "+$6,340 total P&L"),
        ("gray", "it trades the FED??"),
        ("blue", "bought YES at $0.34 on rate cut before July"),
        ("blue", "+$87 on that one trade"),
        ("gray", "while CNBC is still debating it"),
        ("blue", "exactly"),
        ("gray", "how do I copy this bot"),
    ],
]


def render_imessage_frames(
    bot_name: str,
    market: str,
    pnl: int,
    contact: Optional[str] = None,
) -> list[bytes]:
    """Render progressive iMessage screenshots — one per message added.

    Returns a list of PNG bytes, each with one more message than the last.
    Frame 1: first message only. Frame N: all N messages.
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        logger.warning("Playwright not installed")
        return []

    contact = contact or random.choice(FUNNY_CONTACTS)
    template = random.choice(CONVO_TEMPLATES)

    messages = []
    for side, text in template:
        text = text.replace("{pnl}", f"{pnl:,}")
        text = text.replace("{market}", market)
        text = text.replace("{bot}", bot_name)
        messages.append({"side": side, "text": text})

    html_path = TEMPLATES_DIR / "imessage.html"
    html_template = html_path.read_text(encoding="utf-8")

    frames = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1080, "height": 1920})

            # Render each progressive state — crop to actual content height
            for i in range(1, len(messages) + 1):
                subset = messages[:i]
                html = html_template.replace("__MESSAGES__", json.dumps(subset))
                html = html.replace("__CONTACT__", contact)
                page.set_content(html, wait_until="networkidle")
                # Get actual content height
                content_height = page.evaluate("document.body.scrollHeight")
                screenshot = page.screenshot(
                    clip={"x": 0, "y": 0, "width": 1080, "height": min(content_height, 1920)},
                    type="png",
                )
                frames.append(screenshot)

            browser.close()

        logger.info("iMessage frames: %d screenshots (contact: %s)", len(frames), contact)
        return frames

    except Exception as e:
        logger.warning("iMessage frames failed: %s", e)
        return []


def render_reddit_screenshot(posts: list[dict]) -> Optional[bytes]:
    """Render multiple Reddit posts stacked vertically.

    Takes a list of 1-3 posts and renders them all in one tall screenshot.
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None

    html_path = TEMPLATES_DIR / "reddit.html"
    html_template = html_path.read_text(encoding="utf-8")

    # Build HTML with multiple posts
    multi_html = """<!DOCTYPE html><html><head><meta charset="utf-8">
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      body { width: 1080px; background: #030303; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; color: #D7DADC; }
    </style></head><body>"""

    for post in posts:
        # Extract just the <style> content and <div class="post"> from template
        # Simpler: build each post inline
        upvotes = post.get("upvotes", 4200)
        display = f"{upvotes/1000:.1f}k" if upvotes >= 1000 else str(upvotes)
        subreddit = post.get("subreddit", "r/wallstreetbets")
        username = post.get("username", "anon")
        title = post.get("title", "")
        body = post.get("body", "")

        multi_html += f"""
        <div style="background:#1A1A1B; border:1px solid #343536; border-radius:4px; margin:16px 20px; display:flex;">
          <div style="width:50px; padding:12px 0; display:flex; flex-direction:column; align-items:center; gap:4px; background:#161617; border-radius:4px 0 0 4px;">
            <span style="color:#FF4500; font-size:24px;">&#x25B2;</span>
            <span style="color:#FF4500; font-size:15px; font-weight:700;">{display}</span>
            <span style="color:#818384; font-size:24px;">&#x25BC;</span>
          </div>
          <div style="flex:1; padding:14px 18px;">
            <div style="font-size:15px; color:#818384; margin-bottom:8px;">
              <span style="color:#D7DADC; font-weight:700;">{subreddit}</span>
              &middot; u/{username} &middot; 2h
            </div>
            <div style="display:flex; gap:4px; margin-bottom:8px;">
              <span>&#x1F947;</span><span>&#x1F680;</span><span>&#x1F4A0;</span>
              <span style="color:#818384; font-size:13px;">42 awards</span>
            </div>
            <div style="font-size:24px; font-weight:600; color:#D7DADC; line-height:1.3; margin-bottom:12px;">{title}</div>
            <div style="font-size:18px; line-height:1.55; color:#D7DADC; margin-bottom:14px;">{body}</div>
            <div style="display:flex; gap:16px; padding:8px 0; border-top:1px solid #343536; margin-top:8px;">
              <span style="color:#818384; font-size:14px; font-weight:700;">&#x1F4AC; 847 Comments</span>
              <span style="color:#818384; font-size:14px; font-weight:700;">&#x21BB; Share</span>
              <span style="color:#818384; font-size:14px; font-weight:700;">&#x2B50; Save</span>
            </div>
          </div>
        </div>"""

    multi_html += "</body></html>"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1080, "height": 1920})
            page.set_content(multi_html, wait_until="networkidle")
            content_height = page.evaluate("document.body.scrollHeight")
            screenshot = page.screenshot(
                clip={"x": 0, "y": 0, "width": 1080, "height": min(content_height, 1920)},
                type="png",
            )
            browser.close()

        logger.info("Reddit screenshot (%d posts): %d bytes", len(posts), len(screenshot))
        return screenshot

    except Exception as e:
        logger.warning("Reddit screenshot failed: %s", e)
        return None
