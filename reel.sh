#!/bin/bash
# /reel command — generates 3 reels (1 meme, 1 leaderboard, 1 market) and sends to Telegram
cd "$(dirname "$0")"
source .venv/bin/activate
python generate.py --count 3 --output ./reels/
