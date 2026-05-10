"""Competitor intelligence — track what others are doing."""

import logging
from typing import Optional

from analytics.db import get_client

logger = logging.getLogger(__name__)


def add_competitor(username: str, category: str = "meme_creator",
                   niche: str = None, display_name: str = None,
                   follower_count: int = None, notes: str = None) -> Optional[str]:
    """Add a competitor account to track."""
    try:
        client = get_client()
        if not client:
            return None

        # Clean username
        username = username.lstrip("@").strip()

        data = {
            "username": username,
            "category": category,
        }
        if niche:
            data["niche"] = niche
        if display_name:
            data["display_name"] = display_name
        if follower_count:
            data["follower_count"] = follower_count
        if notes:
            data["notes"] = notes

        result = client.table("competitor_accounts").upsert(
            data, on_conflict="username"
        ).execute()
        if result.data:
            return result.data[0]["id"]
        return None
    except Exception as e:
        logger.debug("Add competitor failed: %s", e)
        return None


def log_competitor_reel(
    username: str,
    instagram_url: str = None,
    hook_text: str = None,
    format_type: str = None,
    audio_description: str = None,
    duration_seconds: float = None,
    views: int = None,
    likes: int = None,
    comments: int = None,
    takeaway: str = None,
    tags: list = None,
) -> Optional[str]:
    """Log an observation about a competitor's reel."""
    try:
        client = get_client()
        if not client:
            return None

        username = username.lstrip("@").strip()

        # Get or create the account
        acct = (
            client.table("competitor_accounts")
            .select("id")
            .eq("username", username)
            .limit(1)
            .execute()
        )
        if not acct.data:
            account_id = add_competitor(username)
        else:
            account_id = acct.data[0]["id"]

        if not account_id:
            return None

        # Calculate engagement rate
        engagement_rate = None
        if views and views > 0:
            total_eng = (likes or 0) + (comments or 0)
            engagement_rate = round(total_eng / views, 4)

        data = {"account_id": account_id}
        if instagram_url:
            data["instagram_url"] = instagram_url
        if hook_text:
            data["hook_text"] = hook_text[:500]
        if format_type:
            data["format_type"] = format_type
        if audio_description:
            data["audio_description"] = audio_description
        if duration_seconds:
            data["duration_seconds"] = duration_seconds
        if views is not None:
            data["views"] = views
        if likes is not None:
            data["likes"] = likes
        if comments is not None:
            data["comments"] = comments
        if engagement_rate is not None:
            data["engagement_rate"] = engagement_rate
        if takeaway:
            data["takeaway"] = takeaway[:500]
        if tags:
            data["tags"] = tags

        result = client.table("competitor_reels").insert(data).execute()
        return result.data[0]["id"] if result.data else None
    except Exception as e:
        logger.debug("Log competitor reel failed: %s", e)
        return None


def get_competitors() -> list:
    """Get all active competitor accounts."""
    try:
        client = get_client()
        if not client:
            return []
        result = (
            client.table("competitor_accounts")
            .select("*")
            .eq("is_active", True)
            .execute()
        )
        return result.data or []
    except Exception:
        return []


def get_top_competitor_reels(days: int = 30, limit: int = 10) -> list:
    """Get top competitor reels by engagement rate."""
    try:
        client = get_client()
        if not client:
            return []
        result = (
            client.table("competitor_reels")
            .select("*, competitor_accounts(username, category)")
            .not_.is_("engagement_rate", "null")
            .order("engagement_rate", desc=True)
            .limit(limit)
            .execute()
        )
        return result.data or []
    except Exception:
        return []
