"""Music engine for Devexana Reel Generator.

Downloads trending audio from Instagram Reels, TikTok, YouTube, and SoundCloud.
Detects beats for clip syncing. Manages audio library.

Usage:
    python music.py --url "https://instagram.com/reel/XXX"
    python music.py --urls urls.txt
    python music.py --search "dark phonk beat instrumental" --count 5
    python music.py --beats audio_library/track.mp3
    python music.py --list
"""

import argparse
import json
import logging
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

AUDIO_LIBRARY = Path(__file__).parent / "audio_library"
INDEX_PATH = AUDIO_LIBRARY / "index.json"


def _load_index() -> list[dict]:
    if INDEX_PATH.exists():
        return json.loads(INDEX_PATH.read_text())
    return []


def _save_index(entries: list[dict]) -> None:
    AUDIO_LIBRARY.mkdir(parents=True, exist_ok=True)
    INDEX_PATH.write_text(json.dumps(entries, indent=2))


def _get_duration(path: str) -> float:
    """Get audio duration in seconds via ffprobe."""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", path],
            capture_output=True, text=True, timeout=10,
        )
        return float(result.stdout.strip()) if result.stdout.strip() else 0.0
    except (subprocess.TimeoutExpired, ValueError):
        return 0.0


def download_audio(url: str, mood: str = "moody", output_dir: Optional[str] = None) -> Optional[str]:
    """Download audio from any supported URL via yt-dlp.

    Supports: Instagram Reels, TikTok, YouTube, SoundCloud.
    Returns path to downloaded MP3 file or None on failure.
    """
    out_dir = Path(output_dir) if output_dir else AUDIO_LIBRARY
    out_dir.mkdir(parents=True, exist_ok=True)

    # Use yt-dlp to extract audio
    output_template = str(out_dir / "%(title).80s_%(id)s.%(ext)s")

    cmd = [
        sys.executable, "-m", "yt_dlp",
        "-x", "--audio-format", "mp3",
        "--audio-quality", "0",
        "-o", output_template,
        "--no-playlist",
        "--no-warnings",
    ]

    # Instagram needs cookies
    if "instagram.com" in url:
        cmd.extend(["--cookies-from-browser", "chrome"])

    cmd.append(url)

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

        if result.returncode != 0:
            logger.error("yt-dlp failed: %s", result.stderr[-300:] if result.stderr else "unknown error")
            return None

        # Find the downloaded file (yt-dlp outputs the path)
        for line in result.stdout.splitlines():
            if "[ExtractAudio] Destination:" in line:
                path = line.split("Destination:", 1)[1].strip()
                if os.path.exists(path):
                    _add_to_index(path, url, mood)
                    logger.info("Downloaded: %s", os.path.basename(path))
                    return path

        # Fallback: find most recently modified mp3 in output dir
        mp3s = sorted(out_dir.glob("*.mp3"), key=os.path.getmtime, reverse=True)
        if mp3s:
            path = str(mp3s[0])
            _add_to_index(path, url, mood)
            logger.info("Downloaded: %s", mp3s[0].name)
            return path

        logger.error("Could not find downloaded file")
        return None

    except subprocess.TimeoutExpired:
        logger.error("Download timed out for %s", url)
        return None


def search_youtube(query: str, count: int = 3, mood: str = "moody") -> list[str]:
    """Search YouTube for beats and download audio.

    Returns list of downloaded file paths.
    """
    AUDIO_LIBRARY.mkdir(parents=True, exist_ok=True)
    output_template = str(AUDIO_LIBRARY / "%(title).80s_%(id)s.%(ext)s")

    cmd = [
        sys.executable, "-m", "yt_dlp",
        "-x", "--audio-format", "mp3",
        "--audio-quality", "0",
        "-o", output_template,
        "--no-warnings",
        f"ytsearch{count}:{query}",
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

        if result.returncode != 0:
            logger.error("YouTube search failed: %s", result.stderr[-300:] if result.stderr else "")
            return []

        # Collect downloaded files
        paths = []
        for line in result.stdout.splitlines():
            if "[ExtractAudio] Destination:" in line:
                path = line.split("Destination:", 1)[1].strip()
                if os.path.exists(path):
                    _add_to_index(path, f"ytsearch:{query}", mood)
                    paths.append(path)

        logger.info("Downloaded %d tracks from YouTube search: %s", len(paths), query)
        return paths

    except subprocess.TimeoutExpired:
        logger.error("YouTube search timed out")
        return []


def detect_beats(audio_path: str) -> list[float]:
    """Detect beat positions in an audio file.

    Returns list of beat timestamps in seconds.
    """
    try:
        import librosa
        import numpy as np

        y, sr = librosa.load(audio_path, sr=22050)
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
        beat_times = librosa.frames_to_time(beat_frames, sr=sr)

        # Convert numpy types to plain Python floats
        if isinstance(tempo, np.ndarray):
            tempo = float(tempo[0])
        else:
            tempo = float(tempo)

        logger.info("Detected %d beats at %.0f BPM in %s",
                     len(beat_times), tempo, os.path.basename(audio_path))

        return [float(t) for t in beat_times]

    except ImportError:
        logger.error("librosa not installed. Run: pip install librosa")
        return []
    except Exception as e:
        logger.error("Beat detection failed: %s", e)
        return []


def get_bpm(audio_path: str) -> float:
    """Get BPM of an audio file."""
    try:
        import librosa
        import numpy as np

        y, sr = librosa.load(audio_path, sr=22050)
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        if isinstance(tempo, np.ndarray):
            return float(tempo[0])
        return float(tempo)
    except Exception:
        return 0.0


def _add_to_index(path: str, source_url: str, mood: str) -> None:
    """Add a track to the audio library index."""
    entries = _load_index()

    # Don't add duplicates
    abs_path = os.path.abspath(path)
    if any(e.get("path") == abs_path for e in entries):
        return

    duration = _get_duration(path)
    bpm = get_bpm(path)

    entry = {
        "path": abs_path,
        "filename": os.path.basename(path),
        "source_url": source_url,
        "duration": round(duration, 1),
        "bpm": round(bpm, 1),
        "mood": mood,
        "used_count": 0,
    }

    entries.append(entry)
    _save_index(entries)


def list_library() -> list[dict]:
    """List all tracks in the audio library."""
    return _load_index()


_session_used_tracks: list[str] = []


def get_random_track(mood: Optional[str] = None) -> Optional[str]:
    """Get a random track from the library, optionally filtered by mood.

    Avoids repeating tracks within the same session (batch run).
    Falls back to least-used tracks from the full library.
    """
    import random

    entries = _load_index()
    if not entries:
        return None

    if mood:
        filtered = [e for e in entries if e.get("mood") == mood]
        if not filtered:
            # No exact mood match — filter by BPM range instead
            # Moody tracks should be 80-130 BPM, hype should be 120+
            if mood == "moody":
                filtered = [e for e in entries if 80 <= e.get("bpm", 0) <= 135]
            elif mood == "hype":
                filtered = [e for e in entries if e.get("bpm", 0) >= 110]
            if not filtered:
                filtered = entries
    else:
        filtered = entries

    # Filter out tracks that are too short for the intended use
    filtered = [e for e in filtered if e.get("duration", 30) >= 15]
    if not filtered:
        filtered = entries

    # Exclude tracks already used this session
    not_used_this_session = [
        e for e in filtered if e.get("path") not in _session_used_tracks
    ]

    # If all tracks used this session, reset and allow reuse
    if not not_used_this_session:
        _session_used_tracks.clear()
        not_used_this_session = filtered

    # Sort by used_count (ascending) and pick from the least-used
    not_used_this_session.sort(key=lambda e: e.get("used_count", 0))
    min_used = not_used_this_session[0].get("used_count", 0)
    least_used = [
        e for e in not_used_this_session
        if e.get("used_count", 0) <= min_used + 1
    ]

    chosen = random.choice(least_used)

    # Track this session's usage
    _session_used_tracks.append(chosen.get("path"))

    # Increment used_count
    all_entries = _load_index()
    for e in all_entries:
        if e.get("path") == chosen.get("path"):
            e["used_count"] = e.get("used_count", 0) + 1
    _save_index(all_entries)

    return chosen.get("path")


def batch_download(urls: list[str], mood: str = "moody") -> list[str]:
    """Download audio from a list of URLs."""
    paths = []
    for url in urls:
        url = url.strip()
        if not url or url.startswith("#"):
            continue
        path = download_audio(url, mood=mood)
        if path:
            paths.append(path)
    return paths


# Curated search queries for bulk audio library expansion
BULK_SEARCH_QUERIES = {
    "moody": [
        "dark ambient beat instrumental",
        "moody trap beat instrumental",
        "sad rap beat instrumental",
        "emotional hip hop instrumental",
        "dark piano beat instrumental",
        "night drive beat instrumental",
    ],
    "hype": [
        "hype trap beat instrumental",
        "hard rap beat instrumental",
        "workout motivation beat instrumental",
        "aggressive beat instrumental",
        "bass boosted beat instrumental",
        "gym beat instrumental hard",
    ],
    "cinematic": [
        "cinematic dark beat instrumental",
        "epic orchestral beat instrumental",
        "movie trailer beat instrumental",
        "dramatic piano beat instrumental",
        "cinematic trap beat instrumental",
        "dark cinematic score instrumental",
    ],
}


def bulk_search(count_per_query: int = 2) -> list[str]:
    """Search YouTube for multiple curated queries across moods.

    Downloads count_per_query tracks for each query in BULK_SEARCH_QUERIES.
    Returns all downloaded paths.
    """
    all_paths = []
    for mood, queries in BULK_SEARCH_QUERIES.items():
        for query in queries:
            logger.info("Searching: '%s' (mood: %s)", query, mood)
            paths = search_youtube(query, count=count_per_query, mood=mood)
            all_paths.extend(paths)
            logger.info("  Got %d tracks", len(paths))
    return all_paths


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    parser = argparse.ArgumentParser(description="Music engine for Devexana Reels")
    parser.add_argument("--url", help="Download audio from a single URL (IG Reel, TikTok, YouTube, SoundCloud)")
    parser.add_argument("--urls", help="Path to text file with URLs (one per line)")
    parser.add_argument("--search", help="Search YouTube for beats matching this query")
    parser.add_argument("--count", type=int, default=3, help="Number of results for YouTube search")
    parser.add_argument("--beats", help="Detect beats in an audio file and print timestamps")
    parser.add_argument("--mood", default="moody", help="Mood tag: moody, dark_phonk, cinematic, hype, chill")
    parser.add_argument("--list", action="store_true", help="List all tracks in the audio library")
    parser.add_argument("--bulk", action="store_true", help="Bulk download tracks across all moods (moody, hype, cinematic)")
    parser.add_argument("--bulk-count", type=int, default=2, help="Tracks per query for --bulk mode")

    args = parser.parse_args()

    if args.list:
        entries = list_library()
        if not entries:
            print("Audio library is empty. Use --url or --search to add tracks.")
            return
        print(f"\nAudio Library ({len(entries)} tracks):")
        print("-" * 80)
        for e in entries:
            print(f"  {e['filename']}")
            print(f"    Duration: {e['duration']}s | BPM: {e['bpm']} | Mood: {e['mood']} | Used: {e['used_count']}x")
            print(f"    Source: {e['source_url'][:60]}...")
            print()
        return

    if args.beats:
        beats = detect_beats(args.beats)
        if beats:
            print(f"\nBeats detected: {len(beats)}")
            print(f"BPM: {get_bpm(args.beats):.0f}")
            print(f"Beat timestamps: {[f'{t:.2f}' for t in beats[:20]]}{'...' if len(beats) > 20 else ''}")
        else:
            print("No beats detected.")
        return

    if args.url:
        path = download_audio(args.url, mood=args.mood)
        if path:
            print(f"Downloaded: {path}")
            beats = detect_beats(path)
            print(f"BPM: {get_bpm(path):.0f} | Beats: {len(beats)} | Duration: {_get_duration(path):.1f}s")
        else:
            print("Download failed.")
        return

    if args.urls:
        with open(args.urls) as f:
            urls = f.readlines()
        paths = batch_download(urls, mood=args.mood)
        print(f"Downloaded {len(paths)} tracks.")
        return

    if args.search:
        paths = search_youtube(args.search, count=args.count, mood=args.mood)
        print(f"Downloaded {len(paths)} tracks from YouTube.")
        return

    if args.bulk:
        paths = bulk_search(count_per_query=args.bulk_count)
        print(f"\nBulk download complete: {len(paths)} tracks added.")
        return

    parser.print_help()
    print("\nQuick start:")
    print("  python music.py --search 'dark phonk beat instrumental' --count 3")
    print("  python music.py --bulk                  # Download 36+ tracks across moods")
    print("  python music.py --bulk --bulk-count 3    # 54+ tracks")


if __name__ == "__main__":
    main()
