"""Bridge between Python data generation and Remotion video rendering.

Serializes reel_data to JSON, copies binary assets to remotion/public/tmp/,
invokes `npx remotion render` and returns the output MP4 path.
"""

import json
import logging
import os
import random
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

REMOTION_DIR = Path(__file__).parent / "remotion"
PUBLIC_DIR = REMOTION_DIR / "public"
TMP_DIR = PUBLIC_DIR / "tmp"

# Composition IDs matching Root.tsx
FORMAT_TO_COMPOSITION = {
    "meme": "MemeReel",
    "notification": "NotificationReel",
    "video": "VideoReel",
    "reddit": "RedditReel",
    "leaderboard": "LeaderboardReel",
    "imessage": "IMessageReel",
    "appdemo": "AppDemoReel",
    "moody": "MoodyMontageReel",
}

# Import conversation templates from simulators.py (single source of truth)
from simulators import FUNNY_CONTACTS, CONVO_TEMPLATES


def _ensure_tmp_dir() -> None:
    """Ensure remotion/public/tmp/ exists and is clean."""
    TMP_DIR.mkdir(parents=True, exist_ok=True)


def _copy_asset_to_public(src_path: str, filename: str) -> str:
    """Copy a binary asset into remotion/public/tmp/ and return the relative path."""
    _ensure_tmp_dir()
    dest = TMP_DIR / filename
    shutil.copy2(src_path, dest)
    return f"tmp/{filename}"


def _write_asset_bytes(data: bytes, filename: str) -> str:
    """Write binary data to remotion/public/tmp/ and return the relative path."""
    _ensure_tmp_dir()
    dest = TMP_DIR / filename
    dest.write_bytes(data)
    return f"tmp/{filename}"


def _generate_imessage_data(reel_data: dict) -> dict:
    """Generate iMessage conversation data for the composition."""
    bot_name = reel_data.get("bot_name", "Bot")
    market = reel_data.get("market", "Fed Rate Decision")
    pnl = reel_data.get("total_pnl", 5000)
    contact = random.choice(FUNNY_CONTACTS)

    template = random.choice(CONVO_TEMPLATES)
    messages = []
    for side, text in template:
        text = text.replace("{pnl}", f"{pnl:,}")
        text = text.replace("{market}", market)
        text = text.replace("{bot}", bot_name)
        messages.append({"side": side, "text": text})

    reel_data["imessage_contact"] = contact
    reel_data["imessage_messages"] = messages
    return reel_data


def _generate_reddit_data(reel_data: dict) -> dict:
    """Generate Reddit post data for the composition."""
    from viral_formats import get_random_reddit_post
    posts = [get_random_reddit_post() for _ in range(3)]
    reel_data["reddit_posts"] = posts
    reel_data["clip_title"] = f"Reddit: {posts[0]['title'][:40]}"
    return reel_data


def render_moody_montage(
    quote_text: str,
    pnl_amount: float,
    clip_paths: list[str],
    beat_cut_frames: list[int],
    output_path: str,
    middle_height: int = 1350,
    duration: float = 22.0,
    fps: int = 30,
) -> Optional[str]:
    """Render ONLY the middle montage section using Remotion.

    No hook card, no CTA, no audio — just beat-synced clips with quote/P&L overlays.
    Python handles the PIL sandwich and audio separately.
    """
    _ensure_tmp_dir()

    # Copy clips to public/tmp/
    clip_rel_paths = []
    for i, cp in enumerate(clip_paths):
        if os.path.exists(cp):
            rel = _copy_asset_to_public(cp, f"clip_{i}.mp4")
            clip_rel_paths.append(rel)

    if not clip_rel_paths:
        logger.error("No valid clips to copy for moody montage")
        return None

    # Build props — middle only, no hook/audio
    props = {
        "data": {
            "quote_text": quote_text,
            "pnl_amount": pnl_amount,
            "clip_paths": clip_rel_paths,
            "beat_cut_frames": beat_cut_frames,
        }
    }

    props_file = TMP_DIR / "props.json"
    props_file.write_text(json.dumps(props, default=str), encoding="utf-8")

    duration_frames = int(duration * fps)

    cmd = [
        "npx", "remotion", "render",
        "src/index.ts",
        "MoodyMontageReel",
        os.path.abspath(output_path),
        f"--props={props_file}",
        f"--frames=0-{duration_frames - 1}",
        f"--height={middle_height}",
    ]

    logger.info("Remotion moody middle: %d clips, %ds, %dpx → %s",
                len(clip_rel_paths), int(duration), middle_height, output_path)

    try:
        result = subprocess.run(
            cmd,
            cwd=str(REMOTION_DIR),
            capture_output=True,
            text=True,
            timeout=300,
        )

        if result.returncode != 0:
            logger.error("Remotion moody render failed:\n%s", result.stderr[-500:] if result.stderr else "no output")
            return None

        if os.path.exists(output_path):
            logger.info("Moody middle render complete: %s (%d bytes)", output_path, os.path.getsize(output_path))
            return output_path
        else:
            logger.error("Remotion render produced no output file")
            return None

    except subprocess.TimeoutExpired:
        logger.error("Remotion moody render timed out after 300s")
        return None
    except FileNotFoundError:
        logger.error("npx not found — is Node.js installed?")
        return None
    finally:
        for f in TMP_DIR.glob("*"):
            if f.name != ".gitkeep":
                try:
                    f.unlink()
                except OSError:
                    pass


def render_reel(
    reel_data: dict,
    fmt: str,
    output_path: str,
    duration: float = 8.0,
    fps: int = 30,
    meme_image_bytes: Optional[bytes] = None,
    clip_path: Optional[str] = None,
) -> Optional[str]:
    """Render a reel using Remotion.

    Args:
        reel_data: The reel data dict from data.py
        fmt: Format string (meme, notification, video, reddit, leaderboard, imessage)
        output_path: Where to write the output MP4
        duration: Duration in seconds
        fps: Frames per second
        meme_image_bytes: Optional meme image bytes (for meme/leaderboard formats)
        clip_path: Optional video clip path (for video format)

    Returns:
        The output MP4 path on success, None on failure.
    """
    composition_id = FORMAT_TO_COMPOSITION.get(fmt)
    if not composition_id:
        logger.error("Unknown format for Remotion: %s", fmt)
        return None

    _ensure_tmp_dir()

    # Copy binary assets
    if meme_image_bytes:
        rel_path = _write_asset_bytes(meme_image_bytes, "meme_image.png")
        reel_data["meme_image_path"] = rel_path

    if clip_path and os.path.exists(clip_path):
        rel_path = _copy_asset_to_public(clip_path, "clip.mp4")
        reel_data["clip_path"] = rel_path

    # Generate format-specific data
    if fmt == "imessage":
        reel_data = _generate_imessage_data(reel_data)
    elif fmt == "reddit":
        reel_data = _generate_reddit_data(reel_data)

    # Serialize props to JSON
    props = {"data": reel_data}
    props_file = TMP_DIR / "props.json"
    props_file.write_text(json.dumps(props, default=str), encoding="utf-8")

    # Calculate duration in frames
    duration_frames = int(duration * fps)

    # Build the render command
    cmd = [
        "npx", "remotion", "render",
        "src/index.ts",
        composition_id,
        os.path.abspath(output_path),
        f"--props={props_file}",
        f"--frames=0-{duration_frames - 1}",
    ]

    logger.info("Remotion render: %s → %s (%ds)", composition_id, output_path, duration)

    try:
        result = subprocess.run(
            cmd,
            cwd=str(REMOTION_DIR),
            capture_output=True,
            text=True,
            timeout=120,
        )

        if result.returncode != 0:
            logger.error("Remotion render failed:\n%s", result.stderr[-500:] if result.stderr else "no output")
            return None

        if os.path.exists(output_path):
            logger.info("Remotion render complete: %s (%d bytes)", output_path, os.path.getsize(output_path))
            return output_path
        else:
            logger.error("Remotion render produced no output file")
            return None

    except subprocess.TimeoutExpired:
        logger.error("Remotion render timed out after 120s")
        return None
    except FileNotFoundError:
        logger.error("npx not found — is Node.js installed?")
        return None
    finally:
        # Clean up temp assets
        for f in TMP_DIR.glob("*"):
            if f.name != ".gitkeep":
                try:
                    f.unlink()
                except OSError:
                    pass
