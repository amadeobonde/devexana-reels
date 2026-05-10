"""Reel tracking — fire-and-forget, never breaks generation."""

import logging
from datetime import datetime, timezone
from typing import Optional

from analytics.db import get_client

logger = logging.getLogger(__name__)


def track_reel(
    format: str,
    generator: str,
    hook_text: str = None,
    engage_text: str = None,
    caption: str = None,
    duration_seconds: float = None,
    file_size_kb: float = None,
    screenshot_type: str = None,
    clip_source: str = None,
    audio_track: str = None,
    output_path: str = None,
    content_category: str = None,
    meme_template: str = None,
    screen2_hook: str = None,
) -> Optional[str]:
    """Track a generated reel. Returns reel UUID or None."""
    try:
        client = get_client()
        if not client:
            return None

        data = {
            "format": format,
            "generator": generator,
            "status": "generated",
        }
        # Only include non-None fields
        if hook_text:
            data["hook_text"] = hook_text[:500]
        if engage_text:
            data["engage_text"] = engage_text[:200]
        if caption:
            data["caption"] = caption[:1000]
        if duration_seconds:
            data["duration_seconds"] = duration_seconds
        if file_size_kb:
            data["file_size_kb"] = file_size_kb
        if screenshot_type:
            data["screenshot_type"] = screenshot_type
        if clip_source:
            data["clip_source"] = clip_source
        if audio_track:
            data["audio_track"] = audio_track[:200]
        if output_path:
            data["output_path"] = output_path[:300]
        if content_category:
            data["content_category"] = content_category
        if meme_template:
            data["meme_template"] = meme_template
        if screen2_hook:
            data["screen2_hook"] = screen2_hook[:200]

        result = client.table("reels").insert(data).execute()
        if result.data:
            reel_id = result.data[0]["id"]
            logger.info("Tracked reel: %s (%s/%s)", reel_id[:8], format, generator)
            return reel_id
        return None
    except Exception as e:
        logger.debug("Track reel failed (non-fatal): %s", e)
        return None


def mark_sent(reel_id: str) -> bool:
    """Mark a reel as sent to Telegram."""
    try:
        client = get_client()
        if not client or not reel_id:
            return False
        client.table("reels").update({
            "status": "sent",
            "sent_to_telegram": True,
            "telegram_sent_at": datetime.now(timezone.utc).isoformat(),
        }).eq("id", reel_id).execute()
        return True
    except Exception:
        return False


def mark_posted(reel_id: str, instagram_media_id: str = None) -> bool:
    """Mark a reel as posted to Instagram."""
    try:
        client = get_client()
        if not client or not reel_id:
            return False
        data = {
            "status": "posted",
            "posted_to_instagram": True,
            "instagram_posted_at": datetime.now(timezone.utc).isoformat(),
        }
        if instagram_media_id:
            data["instagram_media_id"] = instagram_media_id
        client.table("reels").update(data).eq("id", reel_id).execute()
        return True
    except Exception:
        return False


def mark_skipped(reel_id: str, reason: str = None) -> bool:
    """Mark a reel as skipped (vibe was off)."""
    try:
        client = get_client()
        if not client or not reel_id:
            return False
        data = {"status": "skipped"}
        if reason:
            data["skip_reason"] = reason[:200]
        client.table("reels").update(data).eq("id", reel_id).execute()
        return True
    except Exception:
        return False


def update_performance(
    reel_id: str,
    views: int = None,
    likes: int = None,
    comments: int = None,
    shares: int = None,
    saves: int = None,
    reach: int = None,
    avg_watch_time: float = None,
    retention: float = None,
) -> bool:
    """Log Instagram performance for a posted reel."""
    try:
        client = get_client()
        if not client or not reel_id:
            return False

        data = {
            "performance_updated_at": datetime.now(timezone.utc).isoformat(),
        }
        if views is not None:
            data["views"] = views
        if likes is not None:
            data["likes"] = likes
        if comments is not None:
            data["comments"] = comments
        if shares is not None:
            data["shares"] = shares
        if saves is not None:
            data["saves"] = saves
        if reach is not None:
            data["reach"] = reach
        if avg_watch_time is not None:
            data["avg_watch_time_seconds"] = avg_watch_time
        if retention is not None:
            data["retention_rate"] = retention

        client.table("reels").update(data).eq("id", reel_id).execute()
        return True
    except Exception:
        return False


def get_last_sent_reel() -> Optional[dict]:
    """Get the most recently sent reel."""
    try:
        client = get_client()
        if not client:
            return None
        result = (
            client.table("reels")
            .select("*")
            .eq("status", "sent")
            .order("telegram_sent_at", desc=True)
            .limit(1)
            .execute()
        )
        return result.data[0] if result.data else None
    except Exception:
        return None


def get_last_posted_reel() -> Optional[dict]:
    """Get the most recently posted reel."""
    try:
        client = get_client()
        if not client:
            return None
        result = (
            client.table("reels")
            .select("*")
            .eq("status", "posted")
            .order("instagram_posted_at", desc=True)
            .limit(1)
            .execute()
        )
        return result.data[0] if result.data else None
    except Exception:
        return None
