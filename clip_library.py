"""Clip library manager for Devexana Reel Generator.

Fetches, preprocesses, and manages dark/moody B-roll clips for montage reels.
Applies NQtrades-style color grading (desaturated, dark, high contrast).

Usage:
    python clip_library.py --fetch 5 --category wall_street
    python clip_library.py --fetch 10 --category all
    python clip_library.py --list
    python clip_library.py --stats
"""

import argparse
import json
import logging
import os
import random
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

CLIP_LIBRARY = Path(__file__).parent / "clip_library"
INDEX_PATH = CLIP_LIBRARY / "index.json"

PEXELS_KEY = os.getenv("PEXELS_API_KEY", "")

# Clip categories with Pexels search queries
CATEGORIES = {
    "wall_street": [
        "wall street building", "new york financial district",
        "stock exchange building", "finance district new york",
        "wall street bull statue", "manhattan financial",
    ],
    "trading_floor": [
        "trading floor", "stock market screens",
        "financial data screens", "computer monitors data",
        "stock ticker screen", "trading desk setup",
    ],
    "luxury_cars": [
        "luxury car night", "sports car driving dark",
        "lamborghini driving", "supercar night city",
        "ferrari driving night", "porsche highway night",
        "car interior night driving", "sports car exhaust",
    ],
    "city_night": [
        "city skyline night", "new york night", "city lights aerial",
        "downtown night", "skyscraper night lights",
        "tokyo night city", "dubai skyline night",
        "chicago night aerial", "london night skyline",
    ],
    "money": [
        "cash money dark", "hundred dollar bills",
        "counting money", "money stack",
        "gold bars vault", "cryptocurrency bitcoin",
        "dollar bills falling", "safe vault money",
    ],
    "jets": [
        "private jet", "airplane takeoff night",
        "jet flying", "aviation luxury",
        "private jet interior", "helicopter city night",
        "airplane wing sunset", "first class luxury",
    ],
    "luxury_lifestyle": [
        "luxury penthouse view", "champagne celebration dark",
        "luxury watch", "rooftop night city",
        "yacht ocean sunset", "designer clothes luxury",
        "cocktail bar dark", "luxury pool night",
    ],
    "architecture": [
        "skyscraper looking up", "modern building glass dark",
        "corporate building night", "glass tower night",
        "modern architecture dark", "bridge night lights",
        "concrete brutalist building", "office building lobby",
    ],
    "nature_dark": [
        "ocean waves dark", "storm clouds dramatic",
        "lightning city", "rain city night",
        "fog forest dark", "mountain storm clouds",
        "dark ocean aerial", "thunderstorm night",
    ],
    "basketball": [
        "basketball court dark", "basketball slam dunk",
        "basketball arena lights", "basketball game night",
        "basketball spinning", "basketball court aerial",
    ],
    "sports_crowd": [
        "sports crowd cheering", "basketball fans celebration",
        "stadium crowd reaction", "sports arena atmosphere",
        "football fans stadium", "concert crowd energy",
    ],
    "gym_fitness": [
        "gym weights dark", "boxing training dark",
        "gym workout motivation", "heavy lifting barbell",
        "running track night", "fitness training dark",
    ],
    "tech_closeups": [
        "computer code screen dark", "typing keyboard dark",
        "server room lights", "circuit board closeup",
        "smartphone screen glow", "hacker coding dark",
    ],
    "ocean_dark": [
        "ocean waves aerial dark", "underwater dark blue",
        "ocean storm waves", "deep sea dark",
        "waves crashing rocks", "surfing dark water",
    ],
}

# Default clip duration in seconds
DEFAULT_CLIP_DURATION = 4.0

# Clips fill entire 1080x1920 frame — hook card and CTA overlay on top with solid backgrounds
CLIP_WIDTH = 1080
CLIP_HEIGHT = 1920


def _load_index() -> list[dict]:
    if INDEX_PATH.exists():
        return json.loads(INDEX_PATH.read_text())
    return []


def _save_index(entries: list[dict]) -> None:
    CLIP_LIBRARY.mkdir(parents=True, exist_ok=True)
    INDEX_PATH.write_text(json.dumps(entries, indent=2))


def _fetch_pexels_videos(query: str, count: int = 5) -> list[dict]:
    """Fetch video URLs from Pexels API."""
    if not PEXELS_KEY:
        logger.warning("PEXELS_API_KEY not set. Cannot fetch clips.")
        return []

    try:
        resp = requests.get(
            "https://api.pexels.com/videos/search",
            headers={"Authorization": PEXELS_KEY},
            params={
                "query": query,
                "per_page": min(count * 2, 30),
                "size": "medium",
            },
            timeout=15,
        )
        resp.raise_for_status()
        videos = resp.json().get("videos", [])

        results = []
        for video in videos:
            files = video.get("video_files", [])
            # Prefer HD files
            hd_files = [f for f in files if f.get("height", 0) >= 720]
            hd_files.sort(key=lambda f: f.get("height", 0), reverse=True)

            if hd_files:
                results.append({
                    "url": hd_files[0]["link"],
                    "width": hd_files[0].get("width", 0),
                    "height": hd_files[0].get("height", 0),
                    "duration": video.get("duration", 0),
                    "pexels_id": video.get("id"),
                })

        return results[:count]

    except requests.RequestException as e:
        logger.warning("Pexels API failed for '%s': %s", query, e)
        return []


def preprocess_clip(input_path: str, output_path: str,
                    duration: float = DEFAULT_CLIP_DURATION) -> bool:
    """Apply NQtrades-style dark/moody color grade and resize.

    - Desaturate to near B&W (saturation=0.3)
    - Darken slightly (brightness=-0.1)
    - Boost contrast (contrast=1.2)
    - Crop/scale to middle area dimensions
    - Trim to specified duration
    """
    # Video filter chain for the NQtrades aesthetic
    # NQtrades aesthetic: desaturated but VISIBLE. Lift shadows so dark clips don't look black.
    vf = (
        f"scale={CLIP_WIDTH}:{CLIP_HEIGHT}:force_original_aspect_ratio=increase,"
        f"crop={CLIP_WIDTH}:{CLIP_HEIGHT},"
        "curves=m='0/0.08 0.25/0.35 0.5/0.55 0.75/0.8 1/1',"
        "eq=saturation=0.5:contrast=1.1:brightness=0.05"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-t", str(duration),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-an",  # Strip audio (montage uses separate audio track)
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        output_path,
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode != 0:
            logger.warning("FFmpeg preprocessing failed: %s", result.stderr[-200:] if result.stderr else "")
            return False
        return True
    except subprocess.TimeoutExpired:
        logger.warning("FFmpeg preprocessing timed out")
        return False


def fetch_clips(category: str, count: int = 5) -> list[str]:
    """Fetch and preprocess clips for a category.

    Returns list of saved clip paths.
    """
    if category not in CATEGORIES:
        logger.error("Unknown category: %s. Available: %s", category, list(CATEGORIES.keys()))
        return []

    cat_dir = CLIP_LIBRARY / category
    cat_dir.mkdir(parents=True, exist_ok=True)

    queries = CATEGORIES[category]
    saved_paths = []
    existing = _load_index()
    existing_ids = {e.get("pexels_id") for e in existing}

    for query in queries:
        if len(saved_paths) >= count:
            break

        videos = _fetch_pexels_videos(query, count=count - len(saved_paths))

        for video in videos:
            if len(saved_paths) >= count:
                break

            # Skip duplicates
            if video.get("pexels_id") in existing_ids:
                continue

            # Download raw clip
            try:
                resp = requests.get(video["url"], timeout=30, stream=True)
                resp.raise_for_status()

                raw_tmp = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
                for chunk in resp.iter_content(chunk_size=8192):
                    raw_tmp.write(chunk)
                raw_tmp.close()

                # Preprocess with moody color grade
                clip_name = f"{category}_{video['pexels_id']}.mp4"
                output_path = str(cat_dir / clip_name)

                if preprocess_clip(raw_tmp.name, output_path):
                    saved_paths.append(output_path)
                    existing_ids.add(video.get("pexels_id"))

                    entry = {
                        "path": os.path.abspath(output_path),
                        "category": category,
                        "pexels_id": video.get("pexels_id"),
                        "query": query,
                        "duration": DEFAULT_CLIP_DURATION,
                        "used_count": 0,
                    }
                    existing.append(entry)
                    logger.info("Saved clip: %s (%s)", clip_name, query)

                os.unlink(raw_tmp.name)

            except (requests.RequestException, OSError) as e:
                logger.warning("Failed to download clip: %s", e)
                continue

    _save_index(existing)
    return saved_paths


def fetch_all_categories(count_per_category: int = 5) -> dict[str, list[str]]:
    """Fetch clips for all categories."""
    results = {}
    for category in CATEGORIES:
        logger.info("Fetching %d clips for category: %s", count_per_category, category)
        paths = fetch_clips(category, count=count_per_category)
        results[category] = paths
        logger.info("  Got %d clips for %s", len(paths), category)
    return results


def get_random_clips(count: int = 8, categories: Optional[list[str]] = None) -> list[str]:
    """Get random clips from the library for a montage.

    Prefers clips with lower used_count. Ensures category diversity.
    """
    entries = _load_index()
    if not entries:
        logger.warning("Clip library is empty. Run: python clip_library.py --fetch 5 --category all")
        return []

    if categories:
        entries = [e for e in entries if e.get("category") in categories]

    if not entries:
        return []

    # Group by category for diversity
    by_category = {}
    for e in entries:
        cat = e.get("category", "unknown")
        by_category.setdefault(cat, []).append(e)

    selected = []
    cats = list(by_category.keys())
    random.shuffle(cats)

    # Round-robin across categories
    i = 0
    while len(selected) < count and any(by_category.values()):
        cat = cats[i % len(cats)]
        if by_category.get(cat):
            # Pick least-used clip from this category
            by_category[cat].sort(key=lambda e: e.get("used_count", 0))
            clip = by_category[cat].pop(0)
            selected.append(clip)
        i += 1
        if i > count * 10:  # Safety
            break

    # Update used_count
    all_entries = _load_index()
    selected_paths = {e["path"] for e in selected}
    for e in all_entries:
        if e.get("path") in selected_paths:
            e["used_count"] = e.get("used_count", 0) + 1
    _save_index(all_entries)

    return [e["path"] for e in selected]


def list_clips() -> dict[str, list[dict]]:
    """List all clips grouped by category."""
    entries = _load_index()
    by_category = {}
    for e in entries:
        cat = e.get("category", "unknown")
        by_category.setdefault(cat, []).append(e)
    return by_category


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    parser = argparse.ArgumentParser(description="Clip library manager for Devexana Reels")
    parser.add_argument("--fetch", type=int, help="Number of clips to fetch per category")
    parser.add_argument("--category", default="all", help="Category to fetch (or 'all')")
    parser.add_argument("--list", action="store_true", help="List all clips in the library")
    parser.add_argument("--stats", action="store_true", help="Show library statistics")

    args = parser.parse_args()

    if args.list or args.stats:
        by_category = list_clips()
        total = sum(len(clips) for clips in by_category.values())

        if not by_category:
            print("Clip library is empty. Use --fetch to add clips.")
            return

        print(f"\nClip Library ({total} clips):")
        print("-" * 60)
        for cat, clips in sorted(by_category.items()):
            print(f"\n  {cat}/ ({len(clips)} clips)")
            if not args.stats:
                for c in clips:
                    print(f"    {os.path.basename(c['path'])} | Used: {c.get('used_count', 0)}x")
        print()
        return

    if args.fetch:
        if args.category == "all":
            results = fetch_all_categories(count_per_category=args.fetch)
            total = sum(len(v) for v in results.values())
            print(f"\nFetched {total} clips across {len(results)} categories.")
        else:
            paths = fetch_clips(args.category, count=args.fetch)
            print(f"\nFetched {len(paths)} clips for {args.category}.")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
