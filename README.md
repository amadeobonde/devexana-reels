# Devexana Reel Generator — Automated Instagram Reels Pipeline

Fully automated content engine that generates, quality-checks, and delivers short-form video content via a Telegram review bot. Produces 6 distinct video formats using AI-generated captions, animated templates, and viral clip libraries — with zero manual editing per reel.

## Problem

Creating consistent short-form content at volume means either spending hours in a video editor or posting low-effort content. This system generates a batch of diverse, on-brand reels in minutes, routes them to Telegram for a one-tap approve/reject review, then posts only the ones that pass quality gates.

## How It Works

```
Content Pump
    │
    ├── Generate batch across all formats (viral, meme, reddit, imessage, leaderboard, moody)
    │        │
    │        ├── Gemini API → AI captions + meme text
    │        ├── yt-dlp → viral clip library
    │        └── MoviePy + Pillow → frame composition
    │
    ├── Quality Gate
    │        ├── File size check (rejects broken renders)
    │        ├── Caption length validation
    │        └── Format-specific thresholds
    │
    └── Telegram Bot → send approved reels for human review → post or discard
```

## Video Formats

| Format | Description |
|--------|-------------|
| **Viral** | Full-frame video clip with animated hook text overlay |
| **Meme** | AI-generated meme image with Gemini captioning |
| **Reddit** | Animated WSB-style Reddit thread scroll (frame-by-frame) |
| **iMessage** | Animated iMessage bubble conversation (typing indicators, bubble pop-in) |
| **Notification** | iOS notification sliding in from top on dark background |
| **Leaderboard** | Branded P&L leaderboard graphic with gold/silver/bronze ranks |
| **Moody Montage** | Cinematic beat-synced highlight reel with audio waveform sync |

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Video composition | MoviePy 1.0+ |
| Graphics | Pillow (PIL) |
| Clip sourcing | yt-dlp |
| Audio analysis | librosa, soundfile |
| AI captions | Gemini API (`google-genai`) |
| Review delivery | Telegram Bot API |
| Format specs | 1080×1920 @ 30fps (Instagram Reels) |

## Key Features

- **Content Pump** — batch generates across all 6 formats, runs quality checks, sends only passing content
- **Telegram Bot** — `/reel`, `/viral N`, `/slides`, `/status` commands for on-demand generation and delivery
- **Quality Gate** — rejects renders below size thresholds, captions with dangling endings or bad truncations
- **Gemini caption guard** — detects and fixes incomplete AI captions (truncated dollar amounts, dangling prepositions)
- **Brand-consistent templates** — all formats share the same design system (colors, fonts, spacing) via `config.py`
- **Fallback library** — if Gemini is unavailable, pulls from a curated caption bank so generation never stops
- **iMessage/Reddit simulation** — frame-by-frame animated recreations of native iOS UI using Pillow + NumPy

## Setup

```bash
git clone https://github.com/amadeobonde/devexana-reels
cd devexana-reels
pip install -r requirements.txt
cp .env.example .env   # fill in your keys
```

**.env keys required:**
```
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...
GEMINI_API_KEY=...
```

## Usage

```bash
# Generate one of every format → send to Telegram for review
python bot.py          # run the Telegram bot, then send /reel

# Generate a batch from the CLI
python generate.py --count 9 --format mix

# Run the quality-controlled content pump (auto-generates + filters)
python content_pump.py

# Specific formats
python generate.py --count 5 --format viral
python generate.py --count 3 --format moody
```

## Project Structure

```
├── bot.py              # Telegram bot (command interface)
├── content_pump.py     # Quality-controlled batch generator
├── generate.py         # CLI entry point
├── video.py            # Core reel composition (hook card + clip + CTA)
├── animated_formats.py # iMessage, Reddit, Notification animators
├── viral_formats.py    # Viral clip overlay format
├── montage.py          # Beat-synced moody montage
├── captions.py         # Gemini caption generation + fallback bank
├── memes.py            # Meme image fetching + Gemini overlay
├── images.py           # Shared graphics primitives (cards, text, logos)
├── clips.py            # Clip library management + yt-dlp integration
├── scripts.py          # AI script generation for moody/viral formats
├── config.py           # Brand colors, video specs, font config
├── simulators.py       # iMessage/Reddit UI frame renderers
├── transitions.py      # Fade, slide, wipe transitions
├── telegram.py         # Telegram API wrapper
└── assets/             # Fonts, logo, HTML templates
```

## What I Learned

- MoviePy's `CompositeVideoClip` with `with_start()` offsets is the cleanest way to animate frame-by-frame sequences — much faster than rendering every frame in a loop
- Gemini truncates captions at sentence boundaries in non-obvious ways; detecting dangling prepositions and incomplete dollar amounts before sending to Telegram saves a lot of manual review
- Beat-syncing with librosa (`beat_track`) + onset detection makes moody montages feel professional with minimal manual editing
- Quality gates should be format-specific: a 40KB meme is suspicious but a 40KB notification reel might be fine

## License

MIT
