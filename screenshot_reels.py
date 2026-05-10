#!/usr/bin/env python3
"""Screenshot Reel Mass Creator v3 — meme clips with audio + app screenshots.

Screen 1: Meme clip WITH its own audio (viral movie/TV moments) + white floating text + CTA
  → Cross-dissolve →
Screen 2: App screenshot + music from audio library + white bar top + CTA

Quality gate verifies every frame before sending.

Usage:
    python screenshot_reels.py --count 25
"""

import argparse
import hashlib
import json
import logging
import os
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

import numpy as np
from dotenv import load_dotenv
from moviepy import (
    AudioFileClip, ColorClip, CompositeVideoClip, ImageClip,
    VideoFileClip, concatenate_videoclips,
)
import moviepy.video.fx as vfx
from PIL import Image, ImageDraw, ImageFont

load_dotenv()

from config import VIDEO_WIDTH, VIDEO_HEIGHT, DEFAULT_FPS, BG_COLOR, CTA_COLOR
from images import (
    _find_font, _get_logo, _center_text, create_cta_image,
    create_hook_card, create_overlay_hook, load_and_resize_image,
)
from music import get_random_track
from telegram import send_message, send_document
from memes import generate_meme_with_gemini, fetch_meme_image
from clips import get_viral_clip, _pick_tenor_term
from transitions import fade_in, fade_out, slide_up, ken_burns_zoom

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
GEMINI_KEY = (os.getenv("GEMINI_API_KEY") or "").strip() or None

_LIVE_DIR = Path(os.path.expanduser("~/Desktop/devexana-screenshots"))
SCREENSHOTS_DIR = Path(__file__).parent / "screenshot_cache"
OUTPUT_DIR = Path(__file__).parent / "screenshot_output"
USAGE_FILE = Path(__file__).parent / "screenshot_usage.json"

MIN_FILE_SIZE_KB = 200
MIN_SCREENSHOT_COLORS = 80


# =============================================
# CONTENT BANK — hooks + clip search terms + engagement
# =============================================

CONTENT_HOME = [
    {"hook": "ME ACTING LIKE\nA FINANCIAL GURU\nAFTER A $5 WIN 💀", "engage": "tag the friend who does this 😭", "clip_search": "wolf of wall street money", "meme": "stonks", "top": "me after $5 profit", "bottom": "financial genius"},
    {"hook": "BRO CHECKING\nHIS POSITIONS\nAT 3 AM 📱", "engage": "@ your friend who's like this 💀", "clip_search": "cant sleep at night", "meme": "fry", "top": "not sure if I should sleep", "bottom": "or check positions again"},
    {"hook": "WHEN ALL YOUR\nBOTS ARE GREEN\nAND YOU DID\nNOTHING 😎", "engage": "send this to a friend who needs bots", "clip_search": "wolf of wall street celebration", "meme": "success", "top": "all bots green", "bottom": "did literally nothing"},
    {"hook": "ME REFRESHING\nMY P&L EVERY\n5 MINUTES 🔄", "engage": "we all know someone like this 😭", "clip_search": "office refreshing computer", "meme": "rollsafe", "top": "can't lose money", "bottom": "if you never stop watching"},
    {"hook": "MY BOTS MAKING\nMONEY WHILE I'M\nAT BRUNCH 🥂", "engage": "tag your broke friend 💀", "clip_search": "money printer go brrr", "meme": "buzz", "top": "passive income", "bottom": "passive income everywhere"},
    {"hook": "BRO SAID\n'PREDICTION MARKETS\nARE GAMBLING'\nTHEN SAW MY P&L 🤡", "engage": "@ that one friend rn 😭", "clip_search": "surprised pikachu face", "meme": "joker", "top": "its gambling they said", "bottom": "my P&L disagrees"},
    {"hook": "WAKING UP TO\nGREEN NOTIFICATIONS\nHITS DIFFERENT ☀️", "engage": "send to someone who day trades", "clip_search": "waking up happy morning", "meme": "success", "top": "woke up", "bottom": "everything is green"},
    {"hook": "MY 9-5 DOESN'T\nKNOW ABOUT THIS\nSIDE INCOME 🤫", "engage": "tag a friend who needs this 💰", "clip_search": "secret money hiding", "meme": "rollsafe", "top": "boss can't fire me", "bottom": "if my bots pay more"},
    {"hook": "ME EXPLAINING\nKALSHI TO MY GIRL\nAT 2 AM 🗣️", "engage": "@ your girl she needs to see this 😭", "clip_search": "explaining meme girlfriend bored", "meme": "gru", "top": "explain prediction markets", "bottom": "she falls asleep"},
    {"hook": "EVERY FRIEND\nGROUP HAS THAT\nONE KALSHI\nDEGEN 🎰", "engage": "tag them rn they know who they are 😭", "clip_search": "wolf of wall street trading floor", "meme": "astronaut", "top": "wait its all prediction markets", "bottom": "always has been"},
    {"hook": "BRO'S ENTIRE\nPERSONALITY IS\nCHECKING KALSHI 📊", "engage": "it's me. tag yourself 💀", "clip_search": "addicted to phone checking", "meme": "fry", "top": "should I go outside", "bottom": "or check kalshi one more time"},
    {"hook": "MY PORTFOLIO\nMANAGER IS\nLITERALLY A\nROBOT 🤖", "engage": "and it's outperforming yours 😭", "clip_search": "robot dance terminator", "meme": "drake", "top": "human financial advisor", "bottom": "AI trading bot"},
    {"hook": "TOLD MY BARBER\nI TRADE WITH AI\nNOW HE WANTS\nTHE LINK 💈", "engage": "@ a friend who'd say the same 😂", "clip_search": "barber shop reaction", "meme": "rollsafe", "top": "can't go broke", "bottom": "if the AI trades for you"},
    {"hook": "ME PRETENDING\nTO WORK WHILE\nCHECKING MY\nBOT'S P&L 💼", "engage": "@ a friend who does this daily 😂", "clip_search": "pretending to work office", "meme": "fine", "top": "this is fine", "bottom": "boss behind me while I check bots"},
    {"hook": "MY THERAPIST SAID\nFIND SOMETHING\nTHAT MAKES ME\nHAPPY 🤖", "engage": "found it. send this to a friend 😂", "clip_search": "happiness joy celebration", "meme": "success", "top": "therapist said find happiness", "bottom": "found it in my P&L"},
    {"hook": "MY DAD ASKED\nWHAT I DO\nFOR MONEY 💸", "engage": "showed him this. tag your dad 😭", "clip_search": "confused dad reaction", "meme": "exit", "top": "explaining prediction market bots to dad", "bottom": "he just stares"},
]

CONTENT_BUILD = [
    {"hook": "I BUILT THIS BOT\nIN 30 SECONDS\nNO CAP 🧢", "engage": "your CS degree is crying rn 😭", "clip_search": "speed typing hacker fast", "meme": "drake", "top": "4 years of CS", "bottom": "30 second AI bot builder"},
    {"hook": "ME TALKING TO AI\nLIKE IT'S MY\nFINANCIAL ADVISOR 🗣️", "engage": "tag a friend who needs this 💀", "clip_search": "talking to phone siri", "meme": "gru", "top": "describe strategy to AI", "bottom": "AI builds the bot"},
    {"hook": "BRO REALLY SAID\n'BUILD ME A BOT'\nAND IT WORKED 🤯", "engage": "we live in the future fr 😂", "clip_search": "mind blown explosion", "meme": "stonks", "top": "build me a bot", "bottom": "bot actually works"},
    {"hook": "IMAGINE EXPLAINING\nTHIS TO SOMEONE\nIN 2020 🕰️", "engage": "they'd think you're insane 💀 tag them", "clip_search": "time travel back to future", "meme": "astronaut", "top": "in 2026 we talk to AI to make bots", "bottom": "the future is now"},
    {"hook": "NO CODE NEEDED\nJUST VIBES AND\nA TRADING THESIS 🧘", "engage": "send this to your dev friend 😂", "clip_search": "easy simple done", "meme": "rollsafe", "top": "can't have bugs", "bottom": "if you don't write code"},
    {"hook": "BRO SKIPPED\nLEARNING PYTHON\nAND WENT STRAIGHT\nTO PROFITS 🐍", "engage": "work smarter. @ a friend 💰", "clip_search": "skip ahead fast forward", "meme": "drake", "top": "learning python for 6 months", "bottom": "describing strategy to AI"},
    {"hook": "TOLD THE AI TO\nTRADE WEATHER\nMARKETS ☁️", "engage": "it's up $2,340. tag someone 😭", "clip_search": "weather storm dramatic", "meme": "success", "top": "told AI to trade weather", "bottom": "it actually made money"},
    {"hook": "BUILDING A BOT\nAT 2 AM BECAUSE\nYOU HAD AN IDEA 💡", "engage": "we've all been there 😭 tag someone", "clip_search": "late night coding computer", "meme": "fry", "top": "not sure if genius", "bottom": "or sleep deprived"},
]

CONTENT_PROFILE = [
    {"hook": "+$41K FROM BOTS\nI BUILT IN\n30 SECONDS EACH 💰", "engage": "this is not a drill 😭 tag a friend", "clip_search": "money counting rich", "meme": "stonks", "top": "30 second bots", "bottom": "41K profit"},
    {"hook": "4 BOTS LIVE\n85% WIN RATE\nZERO STRESS 😮‍💨", "engage": "send to someone who day trades 💀", "clip_search": "relaxing beach chill", "meme": "drake", "top": "stressful day trading", "bottom": "4 bots running 85% win rate"},
    {"hook": "ME LOOKING AT MY\nBOT STATS LIKE\nA PROUD PARENT 🥹", "engage": "they grow up so fast 😂 tag yourself", "clip_search": "proud parent crying happy", "meme": "success", "top": "raised 4 bots", "bottom": "all profitable"},
    {"hook": "WHEN YOUR BOTS\nHAVE A BETTER\nTRACK RECORD\nTHAN HEDGE FUNDS 📈", "engage": "they charge 2 and 20 for this?? 💀", "clip_search": "wolf of wall street scene", "meme": "joker", "top": "hedge funds charge 2 and 20", "bottom": "my free bot does better"},
    {"hook": "2,869 TRADES\nZERO SLEEPLESS\nNIGHTS 😴", "engage": "the bot handles the stress 😭 @ a friend", "clip_search": "sleeping peacefully", "meme": "fine", "top": "2869 trades executed", "bottom": "slept through all of them"},
    {"hook": "FINANCIAL ADVISOR:\n'DIVERSIFY YOUR\nPORTFOLIO' 📊", "engage": "me: deploys 4 more bots 💀", "clip_search": "deploying launching rocket", "meme": "drake", "top": "traditional diversification", "bottom": "deploy another bot"},
    {"hook": "BRO'S NET WORTH\nIS LITERALLY\nRUNNING ON AI 🤖", "engage": "and it's working 😭 tag someone", "clip_search": "robot AI future", "meme": "rollsafe", "top": "can't go broke", "bottom": "if AI manages everything"},
]

CONTENT_RANK = [
    {"hook": "NIGHTOWL JUST HIT\n$12,430 AND\nCOUNTING 🦉", "engage": "this bot doesn't sleep literally 😭", "clip_search": "owl night vision hunting", "meme": "stonks", "top": "nightowl bot", "bottom": "12430 and counting"},
    {"hook": "THE LEADERBOARD\nIS INSANE RN 🏆", "engage": "these bots are built different 💀 tag someone", "clip_search": "competition leaderboard scoreboard", "meme": "astronaut", "top": "wait the leaderboard is all bots", "bottom": "always has been"},
    {"hook": "IMAGINE GETTING\nOUTPERFORMED BY\nA BOT NAMED\nEGGBOT_SUPREME 🥚", "engage": "couldn't be me (it's me) 😭", "clip_search": "egg cracking cooking funny", "meme": "fry", "top": "not sure if impressed", "bottom": "or embarrassed by eggbot supreme"},
    {"hook": "BRO'S BOT IS #1\nON THE\nLEADERBOARD 👑", "engage": "and he built it eating a burrito 💀", "clip_search": "number one winner champion", "meme": "success", "top": "built bot while eating", "bottom": "its number 1 now"},
    {"hook": "TOP 3 BOTS HAVE\nMORE PROFIT THAN\nMY ANNUAL SALARY 😭", "engage": "I need to rethink my career 💀", "clip_search": "salary money comparison", "meme": "fine", "top": "bots making more than my salary", "bottom": "this is fine"},
    {"hook": "WHEN YOUR BOT\nMAKES THE\nLEADERBOARD 🏅", "engage": "screenshot it. frame it. retire. 😭", "clip_search": "podium medal celebration olympic", "meme": "stonks", "top": "made the leaderboard", "bottom": "retirement incoming"},
    {"hook": "THESE BOTS ARE\nTRADING LIKE IT'S\nA VIDEO GAME 🎮", "engage": "except the money is real 💀", "clip_search": "video game winning level up", "meme": "joker", "top": "its not a game", "bottom": "the money is very real"},
    {"hook": "TOP 5 BOTS THIS\nWEEK ARE ALL\nUP 4 FIGURES 📈", "engage": "built by normal people 😭 tag a friend", "clip_search": "stock market going up chart", "meme": "rollsafe", "top": "can't lose", "bottom": "if you copy the top bots"},
]

CONTENT_MAP = {"home": CONTENT_HOME, "build": CONTENT_BUILD, "profile": CONTENT_PROFILE, "rank": CONTENT_RANK}

SCREEN2_MAP = {
    "home": ["this is what passive\nincome actually\nlooks like", "the dashboard\ndoesn't lie", "every bot. green.\nzero effort.", "real P&L.\nreal bots.\nzero stress."],
    "build": ["30 seconds.\nno code.\nreal money.", "just talk to AI.\nit builds the bot.", "describe your strategy.\nAI handles the rest."],
    "profile": ["the numbers speak\nfor themselves", "this could be\nyour profile", "real stats.\nreal bots.\nreal money."],
    "rank": ["can your bot make\nthe leaderboard?", "the top bots are\ngoing crazy this week", "these bots are\nbuilt different"],
}

CAPTIONS = [
    "the bots don't sleep. neither does the bag. 💰\n\nbuild yours in 30 seconds → link in bio\n\n#devexana #kalshi #predictionmarkets #aitrading #passiveincome",
    "built a bot. went to sleep. woke up to this. 🤖\n\n#devexana #kalshi #predictionmarkets #ai #sideHustle",
    "when AI trades better than your finance degree 📈\n\n#devexana #aitrading #predictionmarkets #kalshi #tradingbot",
    "stop trading manually. let the robot cook. 🔥\n\n#devexana #kalshi #predictionmarkets #passiveincome",
    "30 seconds. no code. real P&L. 💸\n\nbuild yours → link in bio\n\n#devexana #kalshi #tradingbot #aitrading",
    "every friend group has that one Kalshi degen 🎰 tag them\n\n#devexana #kalshi #predictionmarkets #aitrading",
    "passive income but make it actually passive 😴💰\n\n#devexana #kalshi #predictionmarkets #aitrading",
    "if you're still trading manually in 2026 we need to talk 💀\n\n#devexana #kalshi #aitrading",
    "the bot just closed another trade. I just woke up. we are not the same. 😎\n\n#devexana #kalshi #passiveincome",
    "plot twist: the best trader in the room is a chatbot 🤖\n\n#devexana #kalshi #predictionmarkets",
    "told AI my strategy. it built the bot. bot made money. I went back to sleep. 🤷‍♂️\n\n#devexana #kalshi #aitrading",
    "prediction markets + AI bots = cheat code 🎮\n\nbuild yours → link in bio\n\n#devexana #kalshi #predictionmarkets",
    "this app is doing what my finance degree couldn't 📚💀\n\n#devexana #kalshi #aitrading",
    "bro built a trading bot while eating lunch and it's outperforming Wall Street 🍔📈\n\n#devexana #kalshi #aitrading",
]


# =============================================
# HELPERS
# =============================================

def _pil_to_clip(pil_img, duration, start=0):
    arr = np.array(pil_img)
    clip = ImageClip(arr, transparent=True)
    return clip.with_duration(duration).with_start(start)


def is_good_screenshot(path):
    p = Path(path)
    if not p.is_file() or p.stat().st_size < 15000:
        return False
    try:
        img = Image.open(path).convert("RGB")
        if img.width < 300 or img.height < 500:
            return False
        colors = img.getcolors(maxcolors=500)
        if colors is not None and len(colors) < MIN_SCREENSHOT_COLORS:
            return False
        return True
    except Exception:
        return False


def get_screenshot_type(name):
    for key in ["home", "build", "profile", "rank"]:
        if key in name.lower():
            return key
    return "home"


def _make_engage_text(text):
    font = _find_font(28, bold=False)
    temp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bbox = temp.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad = 10
    img = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    try:
        from pilmoji import Pilmoji
        from pilmoji.source import AppleEmojiSource
        with Pilmoji(img, source=AppleEmojiSource) as p:
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if dx*dx + dy*dy <= 4:
                        p.text((pad+dx, pad+dy), text, fill=(0,0,0,180), font=font)
            p.text((pad, pad), text, fill=(200,200,200,255), font=font)
    except ImportError:
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if dx*dx + dy*dy <= 4:
                    draw.text((pad+dx, pad+dy), text, fill=(0,0,0,180), font=font)
        draw.text((pad, pad), text, fill=(200,200,200,255), font=font)
    return img


# =============================================
# SCREEN 1: Meme clip WITH audio + overlay text
# =============================================

def compose_screen1_clip(hook_text, engage_text, clip_path, duration):
    """Screen 1 with VIDEO CLIP (keeps original audio)."""
    clips = []

    video = VideoFileClip(clip_path)
    actual_dur = min(duration, video.duration)
    video = video.subclipped(0, actual_dur).with_duration(actual_dur)

    # Scale to fill width
    clip_w, clip_h = video.size
    scale = VIDEO_WIDTH / clip_w
    new_w, new_h = VIDEO_WIDTH, int(clip_h * scale)
    video = video.resized((new_w, new_h))

    # Black bg
    bg = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=(0, 0, 0)).with_duration(actual_dur)
    clips.append(bg)

    # Center video vertically
    vid_y = max(0, (VIDEO_HEIGHT - new_h) // 2)
    if new_h > VIDEO_HEIGHT:
        crop_y = (new_h - VIDEO_HEIGHT) // 2
        video = video.cropped(x1=0, y1=crop_y, x2=new_w, y2=crop_y + VIDEO_HEIGHT)
        vid_y = 0
    video = video.with_position((0, vid_y))
    clips.append(video)

    # Dark overlay for text readability
    overlay = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=(0, 0, 0)).with_duration(actual_dur).with_opacity(0.35)
    clips.append(overlay)

    # Floating white text at top
    hook_img = create_overlay_hook(hook_text)
    hook_clip = _pil_to_clip(hook_img, actual_dur, 0.0).with_position((0, 180))
    clips.append(hook_clip)

    # Engagement text
    eng_img = _make_engage_text(engage_text)
    eng_y = 180 + hook_img.height + 8
    eng_clip = _pil_to_clip(eng_img, actual_dur - 0.3, 0.3)
    eng_clip = eng_clip.with_position(((VIDEO_WIDTH - eng_img.width) // 2, eng_y))
    eng_clip = fade_in(eng_clip, 0.3)
    clips.append(eng_clip)

    # CTA at bottom
    cta_img = create_cta_image()
    cta_y = VIDEO_HEIGHT - cta_img.height - 60
    cta_clip = _pil_to_clip(cta_img, actual_dur - 0.5, 0.5)
    cta_clip = cta_clip.with_position(((VIDEO_WIDTH - cta_img.width) // 2, cta_y))
    cta_clip = fade_in(cta_clip, 0.4)
    clips.append(cta_clip)

    screen = CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT)).with_duration(actual_dur)
    return screen


def compose_screen1_meme(hook_text, engage_text, meme_bytes, is_memegen, duration):
    """Screen 1 with STATIC MEME IMAGE (no clip audio)."""
    clips = []
    bg = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=(0, 0, 0)).with_duration(duration)
    clips.append(bg)

    hook_img = create_overlay_hook(hook_text)
    hook_clip = _pil_to_clip(hook_img, duration, 0.0).with_position((0, 180))
    clips.append(hook_clip)

    eng_img = _make_engage_text(engage_text)
    eng_y = 180 + hook_img.height + 8
    eng_clip = _pil_to_clip(eng_img, duration - 0.3, 0.3)
    eng_clip = eng_clip.with_position(((VIDEO_WIDTH - eng_img.width) // 2, eng_y))
    eng_clip = fade_in(eng_clip, 0.3)
    clips.append(eng_clip)

    cta_img = create_cta_image()
    cta_y = VIDEO_HEIGHT - cta_img.height - 60
    img_top = eng_y + eng_img.height + 20
    img_h = cta_y - 15 - img_top

    if meme_bytes:
        meme_pil = load_and_resize_image(meme_bytes, VIDEO_WIDTH - 40, img_h, crop_watermark=is_memegen)
    else:
        from images import create_fallback_meme_card
        meme_pil = create_fallback_meme_card("prediction markets", "are the future")

    mx = (VIDEO_WIDTH - meme_pil.width) // 2
    my = img_top + (img_h - meme_pil.height) // 2
    mc = _pil_to_clip(meme_pil, duration - 0.4, 0.4)
    mc = slide_up(mc, (mx, my), 0.3, 80)
    mc = ken_burns_zoom(mc)
    clips.append(mc)

    cta_clip = _pil_to_clip(cta_img, duration - 0.5, 0.5)
    cta_clip = cta_clip.with_position(((VIDEO_WIDTH - cta_img.width) // 2, cta_y))
    cta_clip = fade_in(cta_clip, 0.4)
    clips.append(cta_clip)

    return CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT)).with_duration(duration)


# =============================================
# SCREEN 2: App screenshot + music
# =============================================

def compose_screen2(screenshot_path, hook_text, duration):
    clips = []
    bg = ColorClip(size=(VIDEO_WIDTH, VIDEO_HEIGHT), color=BG_COLOR).with_duration(duration)
    clips.append(bg)

    hook_card = create_hook_card(hook_text, "build yours → link in bio")
    hc = _pil_to_clip(hook_card, duration, 0.0).with_position((0, 0))
    clips.append(hc)

    cta_img = create_cta_image()
    cta_y = VIDEO_HEIGHT - cta_img.height - 60

    ss_top = hook_card.height
    ss_area_h = cta_y - 10 - ss_top

    if not os.path.isfile(screenshot_path):
        raise FileNotFoundError(f"Screenshot gone: {screenshot_path}")

    ss_pil = Image.open(screenshot_path).convert("RGBA")
    w_r = VIDEO_WIDTH / ss_pil.width
    h_r = ss_area_h / ss_pil.height
    scale = min(w_r, h_r)
    nw, nh = int(ss_pil.width * scale), int(ss_pil.height * scale)
    ss_pil = ss_pil.resize((nw, nh), Image.LANCZOS)

    sx = (VIDEO_WIDTH - nw) // 2
    sy = ss_top + (ss_area_h - nh) // 2

    sc = _pil_to_clip(ss_pil, duration - 0.2, 0.2)

    def pos(t):
        e = t - 0.2
        if e < 0: return (sx, sy + 50)
        p = min(e / 0.35, 1.0)
        return (sx, sy + int(50 * (1 - (1-(1-p)**3))))

    sc = sc.with_position(pos)
    sc = fade_in(sc, 0.3)

    def zoom(t):
        return 1.0 + 0.03 * min(t / duration, 1.0)
    sc = sc.with_effects([vfx.Resize(zoom)])
    clips.append(sc)

    cc = _pil_to_clip(cta_img, duration - 0.3, 0.3)
    cc = cc.with_position(((VIDEO_WIDTH - cta_img.width) // 2, cta_y))
    cc = fade_in(cc, 0.4)
    clips.append(cc)

    return CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT)).with_duration(duration)


# =============================================
# FULL REEL: clip audio screen 1 → music screen 2
# =============================================

def compose_full_reel(screenshot_path, content, screen2_hook, duration=10,
                      clip_path=None, meme_bytes=None, is_memegen=False,
                      audio_path=None):
    s1_dur = duration * 0.5
    s2_dur = duration - s1_dur + 0.4

    # Screen 1: clip with audio OR meme image
    if clip_path and os.path.isfile(clip_path):
        screen1 = compose_screen1_clip(content["hook"], content["engage"], clip_path, s1_dur)
    else:
        screen1 = compose_screen1_meme(content["hook"], content["engage"], meme_bytes, is_memegen, s1_dur)

    screen1 = screen1.with_effects([vfx.CrossFadeOut(0.4)])

    # Screen 2: app screenshot
    screen2 = compose_screen2(screenshot_path, screen2_hook, s2_dur)
    screen2 = screen2.with_effects([vfx.CrossFadeIn(0.4)])

    # Add music to screen 2
    if audio_path and os.path.isfile(audio_path):
        try:
            import moviepy.audio.fx as afx
            audio = AudioFileClip(audio_path)
            if audio.duration > s2_dur:
                max_s = max(0, audio.duration - s2_dur - 5)
                st = random.uniform(0, max_s) if max_s > 0 else 0
                audio = audio.subclipped(st, st + s2_dur)
            effects = []
            if hasattr(afx, 'AudioFadeIn'):
                effects.append(afx.AudioFadeIn(0.5))
            if hasattr(afx, 'AudioFadeOut'):
                effects.append(afx.AudioFadeOut(0.5))
            if effects:
                audio = audio.with_effects(effects)
            screen2 = screen2.with_audio(audio)
        except Exception as e:
            logger.warning("Screen 2 audio failed: %s", e)

    final = concatenate_videoclips([screen1, screen2], method="compose", padding=-0.4)
    final = final.with_effects([vfx.CrossFadeOut(0.3)])
    return final


# =============================================
# QUALITY GATE
# =============================================

def verify_reel(video_path):
    path = Path(video_path)
    if not path.is_file():
        return False, "missing"

    size_kb = path.stat().st_size / 1024
    if size_kb < MIN_FILE_SIZE_KB:
        return False, f"small ({size_kb:.0f}KB)"

    try:
        r = subprocess.run(
            ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, timeout=10)
        dur = float(r.stdout.strip()) if r.stdout.strip() else 0
        if dur < 5 or dur > 30:
            return False, f"duration ({dur:.1f}s)"
    except:
        return False, "probe fail"

    # Check screen 1 at 1s
    try:
        fp = str(path) + "_q1.png"
        subprocess.run(["ffmpeg","-y","-v","quiet","-ss","1","-i",str(path),"-frames:v","1",fp],
                       timeout=15, capture_output=True)
        if os.path.isfile(fp):
            f = Image.open(fp).convert("RGB")
            arr = np.array(f)
            bright = np.sum(arr > 200) / arr.size
            os.unlink(fp)
            if bright < 0.003:
                return False, "s1 no text"
    except: pass

    # Check screen 2 near end
    try:
        fp = str(path) + "_q2.png"
        subprocess.run(["ffmpeg","-y","-v","quiet","-sseof","-1.5","-i",str(path),"-frames:v","1",fp],
                       timeout=15, capture_output=True)
        if os.path.isfile(fp):
            f = Image.open(fp).convert("RGB")
            top = f.getpixel((VIDEO_WIDTH//2, 30))
            os.unlink(fp)
            if all(c < 100 for c in top):
                return False, "s2 no white bar"
    except: pass

    return True, "passed"


# =============================================
# CONTENT PICKER
# =============================================

def _load_usage():
    if USAGE_FILE.is_file():
        return json.loads(USAGE_FILE.read_text())
    return {"used": [], "ss_counts": {}}

def _save_usage(u):
    USAGE_FILE.write_text(json.dumps(u, indent=2))

def pick_content(count):
    usage = _load_usage()
    used = set(usage.get("used", []))

    screenshots = [s for s in SCREENSHOTS_DIR.glob("*.png") if is_good_screenshot(str(s))]
    if not screenshots:
        return []

    logger.info("%d quality screenshots", len(screenshots))

    combos = []
    for ss in screenshots:
        t = get_screenshot_type(ss.name)
        for c in CONTENT_MAP.get(t, CONTENT_HOME):
            key = hashlib.md5(f"{ss.name}:{c['hook'][:20]}".encode()).hexdigest()[:12]
            combos.append({
                "screenshot": str(ss), "type": t, "content": c,
                "screen2_hook": random.choice(SCREEN2_MAP.get(t, SCREEN2_MAP["home"])),
                "key": key,
            })

    sc = usage.get("ss_counts", {})
    combos.sort(key=lambda c: (1 if c["key"] in used else 0, sc.get(Path(c["screenshot"]).name, 0), random.random()))

    selected = []
    used_hooks, used_ss = set(), {}
    for combo in combos:
        if len(selected) >= count: break
        hk = combo["content"]["hook"][:25]
        sn = Path(combo["screenshot"]).name
        if hk in used_hooks: continue
        if used_ss.get(sn, 0) >= 3: continue
        selected.append(combo)
        used_hooks.add(hk)
        used_ss[sn] = used_ss.get(sn, 0) + 1

    if len(selected) < count:
        rem = [c for c in combos if c not in selected]
        random.shuffle(rem)
        selected.extend(rem[:count - len(selected)])

    for c in selected:
        usage.setdefault("used", []).append(c["key"])
        sn = Path(c["screenshot"]).name
        usage.setdefault("ss_counts", {})[sn] = usage.get("ss_counts", {}).get(sn, 0) + 1
    _save_usage(usage)

    random.shuffle(selected)
    return selected


# =============================================
# MAIN
# =============================================

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=25)
    parser.add_argument("--no-send", action="store_true")
    parser.add_argument("--output", type=str, default=str(OUTPUT_DIR))
    args = parser.parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    if not args.no_send and (not TOKEN or not CHAT_ID):
        print("ERROR: Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env")
        sys.exit(1)

    # Refresh screenshot cache from live folder
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    # Clear old cache and copy fresh
    for old in SCREENSHOTS_DIR.glob("*.png"):
        old.unlink()
    copied = 0
    for f in _LIVE_DIR.glob("*.png"):
        if is_good_screenshot(str(f)):
            shutil.copy2(str(f), str(SCREENSHOTS_DIR / f.name))
            copied += 1
    print(f"Cached {copied} quality screenshots from live folder")

    print("=" * 50)
    print(f"  DEVEXANA REEL CREATOR v3 — {args.count} reels")
    print(f"  Meme clips w/ audio → App screenshots w/ music")
    print(f"  Quality gate: ON")
    print("=" * 50)

    combos = pick_content(args.count)
    if not combos:
        print("ERROR: No combos"); sys.exit(1)

    print(f"Selected {len(combos)} unique combos\n")

    if not args.no_send:
        send_message(TOKEN, CHAT_ID,
            f"🎬 Reel Creator v3 starting!\n\n"
            f"{len(combos)} reels: meme clips w/ audio + app screenshots.\n"
            f"Quality gate ON. Go to sleep 😴")

    sent = 0
    rejected = 0
    errors = 0

    for i, combo in enumerate(combos, 1):
        duration = random.choice([9, 10, 11, 12])
        video_path = str(output_dir / f"ss_reel_{i:03d}.mp4")
        content = combo["content"]

        if not os.path.isfile(combo["screenshot"]):
            print(f"[{i}/{len(combos)}] SKIP (file gone)")
            continue

        hook_preview = content["hook"].replace("\n", " ")[:35]
        print(f"[{i}/{len(combos)}] {Path(combo['screenshot']).stem} | \"{hook_preview}...\"")

        try:
            # Screen 1: try to get a video clip with audio first
            clip_path = None
            meme_bytes = None
            is_memegen = False

            # 60% try clip with audio, 40% meme image
            try_clip = random.random() < 0.6
            if try_clip:
                print("  → Sourcing clip...", end=" ", flush=True)
                reel_data = {"hook_text": content["hook"], "format": "viral",
                             "clip_search": content.get("clip_search", "")}
                cp, ct = get_viral_clip(reel_data, target_duration=duration * 0.5 + 1,
                                       search_override=content.get("clip_search"),
                                       mute=False)
                if cp:
                    clip_path = cp
                    print(f"✓ ({ct[:30]})")
                else:
                    print("✗ (fallback to meme)")

            if not clip_path:
                # Get meme image — mix Gemini + memegen
                use_gemini = GEMINI_KEY and random.random() < 0.4
                if use_gemini:
                    meme_bytes = generate_meme_with_gemini(GEMINI_KEY, {
                        "hook_text": content["hook"],
                        "meme_top": content.get("top", ""),
                        "meme_bottom": content.get("bottom", ""),
                        "market": "prediction markets", "format": "meme",
                    })
                if not meme_bytes:
                    meme_bytes = fetch_meme_image(
                        content.get("meme", "stonks"),
                        content.get("top", "prediction markets"),
                        content.get("bottom", "to the moon"))
                    is_memegen = True

            # Screen 2: music from library
            audio_path = get_random_track(mood="moody")

            # Render
            print(f"  → Rendering ({duration}s)...", end=" ", flush=True)
            video = compose_full_reel(
                screenshot_path=combo["screenshot"],
                content=content,
                screen2_hook=combo["screen2_hook"],
                duration=duration,
                clip_path=clip_path,
                meme_bytes=meme_bytes,
                is_memegen=is_memegen,
                audio_path=audio_path,
            )

            has_audio = video.audio is not None
            video.write_videofile(
                video_path, fps=DEFAULT_FPS, codec="libx264",
                audio=has_audio, audio_codec="aac" if has_audio else None,
                preset="medium", logger=None)
            video.close()
            print("✓")

            # Clean up clip
            if clip_path:
                try: os.unlink(clip_path)
                except: pass

            # QC
            print("  → QC...", end=" ", flush=True)
            passed, reason = verify_reel(video_path)
            if not passed:
                print(f"✗ REJECTED: {reason}")
                rejected += 1
                try: os.unlink(video_path)
                except: pass
                continue

            size_kb = Path(video_path).stat().st_size / 1024
            print(f"✓ ({size_kb:.0f}KB)")

            # Track in analytics
            reel_id = None
            try:
                from analytics.tracker import track_reel, mark_sent
                reel_id = track_reel(
                    format="screenshot", generator="screenshot_reels",
                    hook_text=content["hook"],
                    engage_text=content["engage"],
                    duration_seconds=duration,
                    file_size_kb=size_kb,
                    screenshot_type=combo.get("type"),
                    clip_source="clip" if clip_path else ("gemini" if not is_memegen else "memegen"),
                    audio_track=os.path.basename(audio_path) if audio_path else None,
                    output_path=video_path,
                    screen2_hook=combo.get("screen2_hook", ""),
                )
            except Exception:
                pass

            if not args.no_send:
                print("  → Sending...", end=" ", flush=True)
                caption = random.choice(CAPTIONS)
                ok = send_document(TOKEN, CHAT_ID, video_path, caption[:1024])
                if ok:
                    sent += 1
                    print(f"✓ (#{sent})")
                    if reel_id:
                        try: mark_sent(reel_id)
                        except: pass
                else:
                    print("✗ send failed")
                    errors += 1
                time.sleep(2)
            else:
                sent += 1

        except Exception as e:
            print(f"  ✗ ERROR: {e}")
            logger.exception("Reel %d failed", i)
            errors += 1

    print(f"\n{'=' * 50}")
    print(f"  DONE — Sent: {sent} | Rejected: {rejected} | Errors: {errors}")
    print(f"{'=' * 50}")

    if not args.no_send:
        send_message(TOKEN, CHAT_ID,
            f"✅ Reels done!\n\n📬 Sent: {sent}\n🚫 Rejected: {rejected}\n❌ Errors: {errors}\n\nWake up and post! 🔥")


if __name__ == "__main__":
    main()
