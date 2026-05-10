"""Viral video clip sourcing for Devexana Reel Generator.

Priority for viral format:
  YouTube (iconic TV/movie moments with audio) > KLIPY > Tenor > Pexels
Standard format:
  Tenor > KLIPY > Pexels
Pre-processes with FFmpeg to ensure 1080x1920 format.
"""

import logging
import os
import random
import subprocess
import tempfile
from typing import Optional

import requests

logger = logging.getLogger(__name__)

KLIPY_KEY = os.getenv("KLIPY_API_KEY", "")
PEXELS_KEY = os.getenv("PEXELS_API_KEY", "")
TENOR_KEY = os.getenv("TENOR_API_KEY", "LIVDSRZULELA")  # Demo key works, register for prod

# === TENOR: viral/pop culture clips (best source) ===
# Maps hook vibes to search terms that return recognizable clips
TENOR_HOOKS = {
    "money": ["stonks meme", "money printer go brrr", "wolf of wall street", "making it rain", "show me the money"],
    "motivation": ["david goggins", "sigma male grindset", "cant stop me now", "hustle motivation"],
    "flex": ["giga chad", "andrew tate", "lambo", "drip flex"],
    "reaction": ["gordon ramsay", "steve harvey reaction", "shocked face", "bruh moment"],
    "win": ["fist pump celebration", "touchdown celebration", "lets go", "we did it"],
    "sleep": ["this is fine meme", "sleeping at desk", "night owl"],
    "food": ["eating food", "cooking chef", "gordon ramsay"],
    "gym": ["gym motivation", "workout beast", "david goggins running"],
    "smart": ["big brain meme", "galaxy brain", "i am the danger"],
    "laugh": ["laughing hysterically", "comedy reaction", "lmao"],
}

# === KLIPY: TV/movie scene quotes ===
KLIPY_ICONIC_SEARCHES = [
    "i am the danger",
    "wolf of wall street",
    "i am iron man",
    "you shall not pass",
    "im the captain now",
    "thats what she said",
    "say my name",
    "making money",
    "i did it",
    "stonks",
    "kobe",
    "yes hell yeah",
    "say less",
    "we did it",
    "making it rain",
]

# === PEXELS: cinematic b-roll (fallback) ===
PEXELS_SEARCH_TERMS = [
    "stock market screen", "money cash", "city night lights",
    "laptop dark room", "counting money", "business celebration",
]


def _pick_tenor_term(hook: str) -> str:
    """Pick the best Tenor search term based on hook content."""
    hook_lower = hook.lower()

    if any(w in hook_lower for w in ["sleep", "3am", "rest", "night"]):
        return random.choice(TENOR_HOOKS["sleep"])
    elif any(w in hook_lower for w in ["gym", "chipotle", "burrito"]):
        return random.choice(TENOR_HOOKS["food"] + TENOR_HOOKS["gym"])
    elif any(w in hook_lower for w in ["money", "rent", "$", "flip", "profit", "made"]):
        return random.choice(TENOR_HOOKS["money"] + TENOR_HOOKS["flex"])
    elif any(w in hook_lower for w in ["laugh", "said", "told", "nobody"]):
        return random.choice(TENOR_HOOKS["reaction"] + TENOR_HOOKS["laugh"])
    elif any(w in hook_lower for w in ["built", "30 second", "cheat", "imagine"]):
        return random.choice(TENOR_HOOKS["smart"] + TENOR_HOOKS["motivation"])
    elif any(w in hook_lower for w in ["pov", "bet", "trade", "market", "bot"]):
        return random.choice(TENOR_HOOKS["motivation"] + TENOR_HOOKS["win"])
    else:
        return random.choice(TENOR_HOOKS["motivation"] + TENOR_HOOKS["flex"])


def fetch_tenor_clip(search_term: str, prefer_portrait: bool = True) -> tuple[Optional[str], Optional[str]]:
    """Fetch a clip from Tenor. Returns (mp4_url, clip_title) or (None, None).

    Prefers portrait clips for 9:16 reels.
    """
    try:
        resp = requests.get(
            "https://api.tenor.com/v1/search",
            params={"q": search_term, "key": TENOR_KEY, "limit": 20, "media_filter": "minimal"},
            timeout=15,
        )
        resp.raise_for_status()
        results = resp.json().get("results", [])

        if not results:
            return None, None

        # Filter for portrait clips
        if prefer_portrait:
            portrait = [
                r for r in results
                if r.get("media", [{}])[0].get("mp4", {}).get("dims", [0, 0])[1]
                > r.get("media", [{}])[0].get("mp4", {}).get("dims", [0, 0])[0]
            ]
            pool = portrait if portrait else results
        else:
            pool = results

        clip = random.choice(pool)
        media = clip.get("media", [{}])[0]
        mp4_url = media.get("mp4", {}).get("url")
        title = clip.get("content_description", clip.get("title", search_term))

        if mp4_url:
            # Try to get the looped version (better for reels)
            looped_url = mp4_url.replace("AAAPo/", "AAAPw/")
            logger.info("Tenor clip: '%s' (%s)", title[:40], search_term)
            return looped_url, title

        return None, None

    except requests.RequestException as e:
        logger.warning("Tenor API failed: %s", e)
        return None, None


def fetch_klipy_clip(search_term: Optional[str] = None) -> tuple[Optional[str], Optional[str]]:
    """Fetch a clip from KLIPY. Returns (mp4_url, clip_title) or (None, None)."""
    if not KLIPY_KEY:
        return None, None

    query = search_term or random.choice(KLIPY_ICONIC_SEARCHES)

    try:
        url = f"https://api.klipy.com/api/v1/{KLIPY_KEY}/clips/search"
        resp = requests.get(url, params={"q": query, "limit": 15}, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        clips = data.get("data", {}).get("data", [])

        if not clips:
            return None, None

        clip = random.choice(clips)
        mp4_url = clip.get("file", {}).get("mp4")
        title = clip.get("title", query)

        if mp4_url:
            logger.info("KLIPY clip: '%s'", title[:40])
        return mp4_url, title

    except requests.RequestException as e:
        logger.warning("KLIPY API failed: %s", e)
        return None, None


def fetch_pexels_video(search_term: Optional[str] = None) -> tuple[Optional[str], Optional[str]]:
    """Fetch a portrait video from Pexels. Returns (mp4_url, description) or (None, None)."""
    if not PEXELS_KEY:
        return None, None

    query = search_term or random.choice(PEXELS_SEARCH_TERMS)

    try:
        resp = requests.get(
            "https://api.pexels.com/videos/search",
            headers={"Authorization": PEXELS_KEY},
            params={"query": query, "orientation": "portrait", "per_page": 15, "size": "medium"},
            timeout=15,
        )
        resp.raise_for_status()
        videos = resp.json().get("videos", [])

        good_videos = [v for v in videos if v.get("duration", 0) >= 5]
        if not good_videos:
            good_videos = videos
        if not good_videos:
            return None, None

        video = random.choice(good_videos)
        files = video.get("video_files", [])
        portrait_hd = [f for f in files if f.get("height", 0) >= 720 and f.get("width", 0) < f.get("height", 0)]

        if portrait_hd:
            portrait_hd.sort(key=lambda f: abs(f.get("width", 0) - 1080))
            return portrait_hd[0]["link"], query
        if files:
            return files[0].get("link"), query
        return None, None

    except requests.RequestException as e:
        logger.warning("Pexels API failed: %s", e)
        return None, None


def fetch_youtube_clip(search_term: str, max_duration: int = 15) -> Optional[str]:
    """Search YouTube for a short clip and download it with audio via yt-dlp.

    Returns path to downloaded mp4 or None.
    Best source for iconic TV/movie moments with dialogue.
    """
    out_tmp = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
    out_tmp.close()

    try:
        cmd = [
            "yt-dlp",
            f"ytsearch1:{search_term}",
            "-f", "mp4[height<=1080]/best[height<=1080]",
            "--download-sections", f"*0:00-0:{max_duration:02d}",
            "--no-playlist",
            "--no-warnings",
            "-o", out_tmp.name,
            "--force-overwrites",
            "--socket-timeout", "15",
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=45)

        if result.returncode != 0 or not os.path.exists(out_tmp.name):
            logger.warning("yt-dlp failed: %s", result.stderr[-200:] if result.stderr else "")
            try:
                os.unlink(out_tmp.name)
            except OSError:
                pass
            return None

        if os.path.getsize(out_tmp.name) < 10000:
            os.unlink(out_tmp.name)
            return None

        logger.info("YouTube clip: '%s' (%d bytes)", search_term[:40], os.path.getsize(out_tmp.name))
        return out_tmp.name

    except (subprocess.TimeoutExpired, OSError) as e:
        logger.warning("YouTube clip download failed: %s", e)
        try:
            os.unlink(out_tmp.name)
        except OSError:
            pass
        return None


def _prepare_local_clip(
    local_path: str, target_duration: float = 8.0, mute_audio: bool = False,
) -> Optional[str]:
    """Pre-process a local video file (e.g. from YouTube).

    Scales to 1080px wide maintaining aspect ratio — NO cropping.
    The compositor handles final placement in the reel layout.
    """
    try:
        out_tmp = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
        out_tmp.close()

        if mute_audio:
            audio_args = ["-an"]
        else:
            audio_args = ["-c:a", "aac", "-b:a", "192k"]

        cmd = [
            "ffmpeg", "-y",
            "-i", local_path,
            "-t", str(target_duration),
            "-vf", "scale=1080:-2",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18",
            *audio_args,
            "-movflags", "+faststart",
            "-pix_fmt", "yuv420p",
            out_tmp.name,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        os.unlink(local_path)

        if result.returncode != 0:
            logger.warning("FFmpeg local prep failed: %s", result.stderr[-200:] if result.stderr else "")
            try:
                os.unlink(out_tmp.name)
            except OSError:
                pass
            return None

        logger.info("Prepared local clip: %.1fs, %d bytes", target_duration, os.path.getsize(out_tmp.name))
        return out_tmp.name

    except (OSError, subprocess.TimeoutExpired) as e:
        logger.warning("Local clip prep failed: %s", e)
        return None


def download_and_prepare_clip(
    url: str, target_duration: float = 8.0, mute_audio: bool = False,
    no_loop: bool = False,
) -> Optional[str]:
    """Download a clip and pre-process with FFmpeg.

    Args:
        mute_audio: Strip audio track.
        no_loop: Don't loop short clips (for viral format — use natural length).
    """
    try:
        resp = requests.get(url, timeout=30, stream=True)
        resp.raise_for_status()

        raw_tmp = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
        for chunk in resp.iter_content(chunk_size=8192):
            raw_tmp.write(chunk)
        raw_tmp.close()

        if os.path.getsize(raw_tmp.name) < 10000:
            os.unlink(raw_tmp.name)
            return None

        # Get duration
        probe = subprocess.run(
            ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", raw_tmp.name],
            capture_output=True, text=True, timeout=10,
        )
        clip_duration = float(probe.stdout.strip()) if probe.stdout.strip() else 0

        if clip_duration < 0.5:
            os.unlink(raw_tmp.name)
            return None

        out_tmp = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
        out_tmp.close()

        # Loop short clips ONLY for non-viral formats
        input_args = ["-i", raw_tmp.name]
        if not no_loop and clip_duration < target_duration:
            loop_count = max(1, int(target_duration / clip_duration) + 1)
            if loop_count > 1:
                input_args = ["-stream_loop", str(loop_count)] + input_args

        # Audio handling
        if mute_audio:
            audio_args = ["-an"]
        else:
            audio_args = ["-c:a", "aac", "-b:a", "192k"]

        # For viral (no_loop): scale to width, keep aspect ratio, no crop
        # For standard: scale and crop to fill 1080x1920
        if no_loop:
            vf = "scale=1080:-2"
            duration_arg = str(min(target_duration, clip_duration))
        else:
            vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
            duration_arg = str(target_duration)

        cmd = [
            "ffmpeg", "-y",
            *input_args,
            "-t", duration_arg,
            "-vf", vf,
            "-c:v", "libx264", "-preset", "fast", "-crf", "18",
            *audio_args,
            "-movflags", "+faststart",
            "-pix_fmt", "yuv420p",
            out_tmp.name,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        os.unlink(raw_tmp.name)

        if result.returncode != 0:
            logger.warning("FFmpeg failed: %s", result.stderr[-200:] if result.stderr else "")
            try:
                os.unlink(out_tmp.name)
            except OSError:
                pass
            return None

        logger.info("Prepared clip: %.1fs, %d bytes", target_duration, os.path.getsize(out_tmp.name))
        return out_tmp.name

    except (requests.RequestException, OSError, subprocess.TimeoutExpired) as e:
        logger.warning("Clip download/prepare failed: %s", e)
        return None


def _pick_viral_term(hook: str) -> str:
    """Pick a Tenor search term for viral format — returns real reaction footage, not meme GIFs."""
    from config import VIRAL_TENOR_TERMS

    hook_lower = hook.lower()

    if any(w in hook_lower for w in ["hit", "won", "cash", "printing", "straight", "parlay hit"]):
        return random.choice(VIRAL_TENOR_TERMS["win"])
    elif any(w in hook_lower for w in ["lost", "lose", "down", "bust", "paycheck", "broke"]):
        return random.choice(VIRAL_TENOR_TERMS["lose"])
    elif any(w in hook_lower for w in ["parlay", "bet", "sportsbook", "leg"]):
        return random.choice(VIRAL_TENOR_TERMS["parlay"])
    elif any(w in hook_lower for w in ["bro", "me and", "squad", "friends"]):
        return random.choice(VIRAL_TENOR_TERMS["bro"])
    elif any(w in hook_lower for w in ["pov", "checking", "looking"]):
        return random.choice(VIRAL_TENOR_TERMS["pov"])
    elif any(w in hook_lower for w in ["money", "rent", "$", "profit", "paid"]):
        return random.choice(VIRAL_TENOR_TERMS["money"])
    elif any(w in hook_lower for w in ["sleep", "3am", "night", "woke"]):
        return random.choice(VIRAL_TENOR_TERMS["sleep"])
    elif any(w in hook_lower for w in ["bot", "devexana", "algorithm", "ai"]):
        return random.choice(VIRAL_TENOR_TERMS["bot"])
    elif any(w in hook_lower for w in ["birthday", "cake", "gift"]):
        return random.choice(VIRAL_TENOR_TERMS["birthday"])
    elif any(w in hook_lower for w in ["explain", "asks", "tell", "talk"]):
        return random.choice(VIRAL_TENOR_TERMS["explain"])
    else:
        # Default: mix of celebration and reaction
        all_terms = VIRAL_TENOR_TERMS["win"] + VIRAL_TENOR_TERMS["pov"]
        return random.choice(all_terms)


def get_viral_clip(
    reel_data: dict,
    target_duration: float = 8.0,
    search_override: Optional[str] = None,
    mute: bool = False,
) -> tuple[Optional[str], Optional[str]]:
    """Get a viral clip for a reel. Returns (file_path, clip_description) or (None, None).

    Args:
        search_override: Explicit search term (e.g. from Gemini's clip_search). Skips term mapping.
        mute: Strip audio from the clip (for viral format).

    Priority: Tenor (viral) > KLIPY (TV/movies) > Pexels (b-roll)
    """
    hook = reel_data.get("hook_text", "").replace("\n", " ")
    is_viral = reel_data.get("format") == "viral"

    if is_viral:
        # VIRAL FORMAT: iconic TV/movie moments with audio
        # Priority: YouTube (exact scene match) > KLIPY > Tenor > Pexels
        search_term = search_override or _pick_viral_term(hook)

        # 1. YouTube via yt-dlp — best for exact iconic moments with audio
        #    Searches by video title so "matrix neo dodge bullets" actually finds Matrix
        yt_path = fetch_youtube_clip(search_term + " scene", max_duration=int(target_duration) + 2)
        if yt_path:
            prepared = _prepare_local_clip(yt_path, target_duration, mute_audio=mute)
            if prepared:
                return prepared, search_term

        # 2. KLIPY — TV/movie clips (backup)
        clip_url, clip_title = fetch_klipy_clip(search_term)
        if clip_url:
            path = download_and_prepare_clip(clip_url, target_duration, mute_audio=mute, no_loop=True)
            if path:
                return path, clip_title

        # 3. Tenor — meme GIFs (no audio but recognizable moments)
        clip_url, clip_title = fetch_tenor_clip(search_term)
        if clip_url:
            path = download_and_prepare_clip(clip_url, target_duration, mute_audio=mute, no_loop=True)
            if path:
                return path, clip_title

        # 4. Pexels — stock footage fallback
        pexels_url, clip_title = fetch_pexels_video(search_term)
        if pexels_url:
            path = download_and_prepare_clip(pexels_url, target_duration, mute_audio=mute, no_loop=True)
            if path:
                return path, clip_title
    else:
        # STANDARD FORMAT: Tenor first (best for meme clips)
        if search_override:
            tenor_term = search_override
        else:
            tenor_term = _pick_tenor_term(hook)

        clip_url, clip_title = fetch_tenor_clip(tenor_term)
        if clip_url:
            path = download_and_prepare_clip(clip_url, target_duration, mute_audio=mute)
            if path:
                return path, clip_title

        # 2. KLIPY
        klipy_term = random.choice(KLIPY_ICONIC_SEARCHES)
        clip_url, clip_title = fetch_klipy_clip(klipy_term)
        if clip_url:
            path = download_and_prepare_clip(clip_url, target_duration, mute_audio=mute)
            if path:
                return path, clip_title

        # 3. Pexels
        pexels_url, clip_title = fetch_pexels_video()
        if pexels_url:
            path = download_and_prepare_clip(pexels_url, target_duration, mute_audio=mute)
            if path:
                return path, clip_title

    return None, None
