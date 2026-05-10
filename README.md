# viralreels

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![AI Powered](https://img.shields.io/badge/AI-Claude%20%7C%20Gemini-8B5CF6.svg)](https://anthropic.com)
[![MoviePy 2.x](https://img.shields.io/badge/video-MoviePy%202.x-orange.svg)](https://zulko.github.io/moviepy/)
[![Pexels](https://img.shields.io/badge/b--roll-Pexels%20API-05A081.svg)](https://www.pexels.com/api/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**Input a topic or trend. Get a ready-to-post vertical comedy video.**

viralreels is a fully automated AI pipeline that turns a topic (or today's top trending search) into a polished 9:16 short-form video — script, voiceover, B-roll, synced captions, background music, and a Telegram review gate so nothing posts without your sign-off.

Built to show how AI can systematically accelerate social media content creation, SEO-driven trend targeting, and high-volume creative output at near-zero marginal cost.

---

## What it does

```
topic / daily trend
        │
        ▼
  ┌─────────────────────────────────────────────────────────┐
  │                      pipeline                           │
  │                                                         │
  │  trends.py ──────► scripts.py ──────► quality.py        │
  │  Google Trends      Claude / Gemini    humor 1-10        │
  │  Reddit hot posts   comedy script     cringe 1-10        │
  │                                       retry ×3 if fail   │
  │                            │                             │
  │                            ▼                             │
  │  tts.py ──────────────► assembly.py                      │
  │  ElevenLabs TTS           Pexels B-roll                  │
  │  word timestamps   +      PIL captions synced            │
  │  pyttsx3 fallback  +      music bed -14dB (MoviePy 2.x)  │
  │                            │                             │
  │                            ▼                             │
  │  export.py                                               │
  │  9:16 Reels · 1:1 feed · 16:9 YouTube · thumbnail        │
  │                            │                             │
  │                            ▼                             │
  │  bot.py — Telegram review  ✅ Approve / 🔄 Regen / ❌ Skip│
  └─────────────────────────────────────────────────────────┘
```

---

## Why it matters for content + SEO

| Capability | How viralreels uses it |
|---|---|
| **Trend targeting** | Pulls daily Google Trends + Reddit hot posts, scores by relevance — content is always on-trend |
| **AI scriptwriting** | Claude Opus writes hook → body → punchline in structured JSON; quality gate auto-rejects cringe > 7 and humor < 6 |
| **Keyword-rich captions** | Auto-generated captions with trending hashtags baked in at generation time |
| **Volume at scale** | `python main.py batch --count 10` queues 10 unique videos end-to-end; SQLite dedup prevents repeats |
| **Multi-format** | Single render → 9:16 (Reels/TikTok), 1:1 (feed), 16:9 (Shorts) — all platforms from one run |
| **Human review gate** | Telegram bot sends preview + script before anything posts; approve/regenerate/skip inline |

---

## Quick start

```bash
# Install
git clone https://github.com/amadeobonde/viralreels
cd viralreels
uv sync           # or: pip install -e .

# Configure
cp .env.example .env
# Fill in ANTHROPIC_API_KEY (or GEMINI_API_KEY) + PEXELS_API_KEY + TELEGRAM_*

# Generate one reel from a topic
python main.py generate "developers vs production deployments"

# Auto-pick today's top trend
python main.py generate --trend

# Queue 5 for Telegram review
python main.py batch --count 5

# Start review bot daemon
python main.py bot

# Quick relatable meme (no LLM needed)
python viral_memes.py --count 1
```

---

## Tech stack

| Layer | Tool |
|---|---|
| Script generation | Claude Opus 4.5 / Gemini 2.5 Flash |
| Quality gate | Claude / Gemini — humor + cringe scoring |
| Voiceover | ElevenLabs (word-level timestamps) → pyttsx3 fallback |
| B-roll | Pexels Video API (royalty-free, portrait) |
| Music bed | Freesound API / local library, auto-ducked −14 dB |
| Video assembly | MoviePy 2.x + PIL caption overlays |
| Trend ingestion | pytrends (Google Trends) + praw (Reddit) |
| Review bot | python-telegram-bot 21.x async |
| Dedup tracking | SQLite via sqlite-utils |
| CLI | Typer + Rich |

---

## Pipeline output example

**Topic:** `developers vs production deployments` · **Style:** self-aware dev humor

> **Hook:** "Is 'deploy' short for 'destroy'?"
>
> Your code works flawlessly on localhost. You merge. You deploy. The servers disagree.
>
> **Punchline:** "Hot take: prod doesn't have bugs. It has features you forgot to spec."

Quality gate: humor **7/10** · cringe **2/10** · recruiter-safe ✅
Output: 27s · 9:16 1080×1920 · Pexels B-roll + music · sent to Telegram for review

---

## Project structure

```
viralreels/          # Core AI pipeline package
  trends.py          # Google Trends + Reddit ingestion
  scripts.py         # Claude/Gemini script generation
  quality.py         # AI quality gate (humor + cringe scoring)
  tts.py             # ElevenLabs TTS + pyttsx3 fallback
  broll.py           # Pexels B-roll fetcher
  music.py           # Freesound + local audio library
  assembly.py        # MoviePy 2.x video assembly
  export.py          # Multi-format export + thumbnail
  bot.py             # Telegram review bot
  db.py              # SQLite dedup + run history
  models.py          # Pydantic v2 schemas
  config.py          # pydantic-settings loader
viral_memes.py       # Standalone meme reel generator
main.py              # Typer CLI (generate / batch / bot)
config.yaml          # Tunable defaults
```

---

## Environment variables

| Variable | Required | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | one of these | Script generation + quality gate |
| `GEMINI_API_KEY` | one of these | Fallback LLM |
| `PEXELS_API_KEY` | yes | Royalty-free B-roll |
| `ELEVENLABS_API_KEY` | optional | Word-level TTS (falls back to pyttsx3) |
| `FREESOUND_API_KEY` | optional | Music bed (falls back to local audio_library/) |
| `REDDIT_CLIENT_ID/SECRET` | optional | Reddit trend ingestion |
| `TELEGRAM_BOT_TOKEN` | yes | Review bot |
| `TELEGRAM_CHAT_ID` | yes | Review bot destination |
