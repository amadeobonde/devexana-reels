from __future__ import annotations
import logging
import random
import tempfile
from pathlib import Path
from typing import Optional
import httpx

logger = logging.getLogger(__name__)

PEXELS_VIDEO_URL = "https://api.pexels.com/videos/search"


def search_pexels_videos(api_key: str, query: str, per_page: int = 10) -> list[dict]:
    if not api_key:
        logger.warning("No PEXELS_API_KEY set")
        return []
    try:
        r = httpx.get(
            PEXELS_VIDEO_URL,
            headers={"Authorization": api_key},
            params={"query": query, "per_page": per_page, "orientation": "portrait"},
            timeout=15,
        )
        r.raise_for_status()
        return r.json().get("videos", [])
    except Exception as e:
        logger.warning("Pexels search failed for '%s': %s", query, e)
        return []


def pick_video_file(video: dict, min_duration: int = 5) -> Optional[str]:
    """Pick the best video file URL — prefer HD portrait."""
    files = video.get("video_files", [])
    portrait = [f for f in files if f.get("width", 0) < f.get("height", 1)]
    if not portrait:
        portrait = files
    # prefer 1080p or highest quality
    portrait.sort(key=lambda f: f.get("height", 0), reverse=True)
    for f in portrait:
        if f.get("link"):
            return f["link"]
    return None


def download_clip(url: str, dest: str) -> bool:
    try:
        with httpx.stream("GET", url, timeout=60, follow_redirects=True) as r:
            r.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in r.iter_bytes(chunk_size=8192):
                    f.write(chunk)
        return True
    except Exception as e:
        logger.warning("Clip download failed: %s", e)
        return False


def fetch_broll_clips(api_key: str, query: str, count: int = 5, tmp_dir: str = "/tmp") -> list[str]:
    """Download `count` B-roll clips. Returns list of local file paths."""
    videos = search_pexels_videos(api_key, query, per_page=max(count * 2, 15))
    if not videos:
        # Fallback: try a generic query
        videos = search_pexels_videos(api_key, "technology office abstract", per_page=15)

    random.shuffle(videos)
    paths = []
    for video in videos:
        if len(paths) >= count:
            break
        url = pick_video_file(video)
        if not url:
            continue
        dest = str(Path(tmp_dir) / f"broll_{video['id']}.mp4")
        if download_clip(url, dest):
            paths.append(dest)
    return paths
