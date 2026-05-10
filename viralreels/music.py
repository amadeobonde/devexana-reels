from __future__ import annotations
import logging
import random
from pathlib import Path
from typing import Optional
import httpx

logger = logging.getLogger(__name__)

FREESOUND_SEARCH = "https://freesound.org/apiv2/search/text/"
FREESOUND_DOWNLOAD = "https://freesound.org/apiv2/sounds/{id}/download/"


def fetch_freesound_track(api_key: str, query: str = "upbeat background music", tmp_dir: str = "/tmp") -> Optional[str]:
    if not api_key:
        return None
    try:
        r = httpx.get(
            FREESOUND_SEARCH,
            params={"query": query, "fields": "id,name,previews", "filter": "duration:[5 TO 120]", "token": api_key},
            timeout=15,
        )
        r.raise_for_status()
        results = r.json().get("results", [])
        if not results:
            return None
        pick = random.choice(results[:10])
        preview_url = pick.get("previews", {}).get("preview-hq-mp3") or pick.get("previews", {}).get("preview-lq-mp3")
        if not preview_url:
            return None
        dest = str(Path(tmp_dir) / f"music_{pick['id']}.mp3")
        with httpx.stream("GET", preview_url, timeout=30, follow_redirects=True) as resp:
            resp.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in resp.iter_bytes(8192):
                    f.write(chunk)
        return dest
    except Exception as e:
        logger.warning("Freesound fetch failed: %s", e)
        return None


def get_local_music_track() -> Optional[str]:
    """Pick a random track from audio_library/ directory."""
    lib = Path("audio_library")
    if not lib.is_dir():
        return None
    tracks = list(lib.glob("*.mp3")) + list(lib.glob("*.wav"))
    if not tracks:
        return None
    return str(random.choice(tracks))


def get_music_track(freesound_key: str = "", tmp_dir: str = "/tmp") -> Optional[str]:
    if freesound_key:
        track = fetch_freesound_track(freesound_key, tmp_dir=tmp_dir)
        if track:
            return track
    return get_local_music_track()
