# viralreels

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Powered by Claude](https://img.shields.io/badge/powered%20by-Claude%20Opus-8B5CF6.svg)](https://anthropic.com)
[![MoviePy 2.x](https://img.shields.io/badge/moviepy-2.x-orange.svg)](https://zulko.github.io/moviepy/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**Input a topic. Get a ready-to-post vertical comedy video.**

viralreels is an end-to-end AI pipeline that turns a topic (or the day's top tech trend) into a polished 9:16 short-form video — complete with scripted comedy, voiceover, B-roll, captions, background music, and a Telegram review bot so nothing posts without your approval.

---

## Architecture

```
topic / trend
      |
      v
+-------------------------------------------------------------+
|                        pipeline                             |
|                                                             |
|  trends.py          scripts.py         quality.py          |
|  +----------+       +----------+       +----------+        |
|  | Google   |------>|  Claude  |------>|  Claude  |        |
|  | Trends   |       | Opus 4.5 |       | Opus 4.5 |        |
|  | Reddit   |       | (script) |       | (review) |        |
|  +----------+       +----------+       +----------+        |
|                           |                  |              |
|                     approved?  -- no --> retry (max 3x)    |
|                           | yes                             |
|                           v                                 |
|  tts.py             broll.py           music.py            |
|  +----------+       +----------+       +----------+        |
|  |ElevenLabs|       |  Pexels  |       |Freesound |        |
|  |(Rachel)  |       |  B-roll  |       | / local  |        |
|  |pyttsx3   |       |  clips   |       | library  |        |
|  |fallback  |       +----------+       +----------+        |
|  +----------+             |                  |              |
|        |                  v                  |              |
|        +-----------> assembly.py <-----------+             |
|                     +----------+                            |
|                     | MoviePy  |  B-roll + voice +          |
|                     |  2.x     |  music + PIL captions      |
|                     +----------+                            |
|                           |                                 |
|                           v                                 |
|                     export.py                               |
|                     +------------------------------+        |
|                     |  9:16 reels  1:1 feed        |        |
|                     |  16:9 youtube   thumbnail    |        |
|                     +------------------------------+        |
|                           |                                 |
|                           v                                 |
|                       bot.py                                |
|                     +----------+                            |
|                     | Telegram |  Approve / Regen / Skip    |
|                     |  review  |                            |
|                     +----------+                            |
+-------------------------------------------------------------+
                           |
                    output/{id}_reels.mp4
                    output/{id}_feed.mp4
                    output/{id}_youtube.mp4
                    output/{id}_thumb.jpg
```

---

## Features

- **AI Comedy Scripts** — Claude Opus 4.5 writes punchy 25-30s scripts with a scroll-stopping hook, tight body, and hard punchline. A quality gate auto-rejects weak scripts and retries with a different style (up to 3 attempts).
- **Voice Synthesis** — ElevenLabs (Rachel, `eleven_turbo_v2_5`) with word-level timestamps for caption sync. Falls back to `pyttsx3` when no key is set.
- **B-roll from Pexels** — Royalty-free vertical video clips fetched and center-cropped to 9:16 automatically.
- **Background Music** — Freesound API with auto-ducking (-14 dB under voice), or picks randomly from a local `audio_library/` folder.
- **Burned-in Captions** — PIL-rendered word-grouped captions at 72% screen height, Impact font, white text with black stroke. No ImageMagick required.
- **Multi-format Export** — 9:16 Reels, 1:1 Feed, 16:9 YouTube — all from a single assembly pass.
- **Trending Topics** — Pulls from Google Trends and Reddit (`r/ProgrammerHumor`, `r/programming`, etc.) and boosts dev-relevant topics automatically.
- **Telegram Review Bot** — Videos are sent to your Telegram chat for one-tap Approve / Regenerate / Skip before anything goes live.
- **SQLite Dedup** — Every topic is hashed and logged. No accidentally generating the same bit twice.

---

## Setup

### 1. Clone and install

```bash
git clone <repo-url>
cd devexanareels

# Using uv (recommended)
uv sync

# Or pip
pip install -e .
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and fill in your API keys
```

Required:
- `ANTHROPIC_API_KEY` — for script generation and quality scoring
- `PEXELS_API_KEY` — for B-roll video search

Optional (each has a fallback):
- `ELEVENLABS_API_KEY` — falls back to pyttsx3
- `FREESOUND_API_KEY` — falls back to `audio_library/` local tracks
- `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` — for Reddit trending topics
- `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID` — for review bot

### 3. (Optional) Add local music

Drop `.mp3` or `.wav` files into `audio_library/`. The pipeline will pick one randomly as the music bed when Freesound is unavailable.

---

## Usage

### Generate one reel

```bash
# From a specific topic
python main.py generate "vibe coding"

# Auto-pick today's top tech trend
python main.py generate --trend

# Pick a style
python main.py generate "AI startup funding" --style "tech bro satire"

# Available styles:
#   self-aware dev humor | tech bro satire | absurdist | deadpan explainer

# Skip Telegram send
python main.py generate "tabs vs spaces" --no-telegram
```

### Batch generate

```bash
# Generate 5 reels from trending topics
python main.py batch --count 5

# From a custom topics file (one topic per line)
python main.py batch --topics-file topics.txt --count 10

# No trend scraping, just the file
python main.py batch --no-trend --topics-file topics.txt
```

### Telegram review bot

```bash
# Start the review daemon
python main.py bot

# Then in your Telegram chat:
# /start  -- intro message
# /next   -- pull next queued reel for review
# Inline buttons: Approve | Regenerate | Skip
```

---

## Sample Output

```
viralreels -- generating reel
Topic: AI replacing junior devs
Style: self-aware dev humor

Job a3f1b2c4 | topic: AI replacing junior devs
  Script attempt 1/3 (style: self-aware dev humor)
  Hook: "I trained my replacement on my own Stack Overflow answers."
  Quality: humor=8/10  cringe=3/10  APPROVED
  Strong hook with specific self-deprecation; punchline lands cleanly.
  Generating voiceover... done
  Fetching B-roll: 'office worker computer'... 6 clips
  Assembling video... done
  Exporting formats... 3 formats
  Sending to Telegram for review... done

Done! Reel saved to: output/a3f1b2c4_reels.mp4
```

Generated files:

```
output/
  a3f1b2c4_reels.mp4     # 1080x1920  9:16  ~30s
  a3f1b2c4_feed.mp4      # 1080x1080  1:1
  a3f1b2c4_youtube.mp4   # 1920x1080  16:9
  a3f1b2c4_thumb.jpg     # JPEG thumbnail
```

---

## Configuration

Edit `config.yaml` to tune behavior without touching code:

```yaml
voice:
  provider: elevenlabs        # elevenlabs | pyttsx3
  voice_id: "21m00Tcm4TlvDq8ikWAM"  # Rachel

quality:
  min_humor: 6               # reject scripts scoring below this
  max_cringe: 7              # reject scripts scoring above this
  max_attempts: 3            # retry budget per topic

video:
  fps: 30
  music_duck_db: -14         # how much to duck music under voice

trends:
  subreddits:
    - ProgrammerHumor
    - programming
```

---

## Stack

| Layer | Technology |
|-------|-----------|
| Script AI | Claude Opus 4.5 (Anthropic) |
| Quality Gate | Claude Opus 4.5 (Anthropic) |
| Voice | ElevenLabs `eleven_turbo_v2_5` / pyttsx3 |
| B-roll | Pexels Videos API |
| Music | Freesound API / local library |
| Video | MoviePy 2.x + FFmpeg |
| Captions | Pillow (PIL) — no ImageMagick |
| Trends | pytrends (Google) + PRAW (Reddit) |
| Review | python-telegram-bot 21.x |
| Storage | SQLite via sqlite-utils |
| CLI | Typer + Rich |

---

## Project Structure

```
devexanareels/
├── main.py                  # CLI entrypoint (generate / batch / bot)
├── config.yaml              # Tunable pipeline config
├── pyproject.toml           # Package + dependencies
├── .env.example             # API key template
│
├── viralreels/              # Core pipeline package
│   ├── __init__.py
│   ├── models.py            # Pydantic v2 data models
│   ├── config.py            # Settings loader (pydantic-settings)
│   ├── db.py                # SQLite dedup + run history
│   ├── trends.py            # Google Trends + Reddit scraper
│   ├── scripts.py           # Claude script generation
│   ├── quality.py           # Claude quality gate
│   ├── tts.py               # ElevenLabs / pyttsx3 voiceover
│   ├── broll.py             # Pexels B-roll fetcher
│   ├── music.py             # Freesound / local music
│   ├── assembly.py          # MoviePy video assembly + captions
│   ├── export.py            # Multi-format export + thumbnail
│   └── bot.py               # Telegram review bot
│
└── audio_library/           # Drop .mp3/.wav files here for local music
```

---

## License

MIT
