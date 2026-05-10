"""Analytics reports — for Telegram commands and Claude advisory."""

import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

from analytics.db import get_client

logger = logging.getLogger(__name__)


def weekly_summary(weeks_ago: int = 0) -> str:
    """Generate a weekly summary report as formatted text."""
    try:
        client = get_client()
        if not client:
            return "Analytics not configured."

        now = datetime.now(timezone.utc)
        week_start = now - timedelta(days=now.weekday() + 7 * weeks_ago)
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
        week_end = week_start + timedelta(days=7)

        # Get all reels in this period
        result = (
            client.table("reels")
            .select("*")
            .gte("created_at", week_start.isoformat())
            .lt("created_at", week_end.isoformat())
            .execute()
        )
        reels = result.data or []

        if not reels:
            return "No reels tracked this week."

        generated = len(reels)
        sent = sum(1 for r in reels if r.get("status") in ("sent", "posted", "skipped"))
        posted = sum(1 for r in reels if r.get("status") == "posted")
        skipped = sum(1 for r in reels if r.get("status") == "skipped")

        # Performance of posted reels
        posted_reels = [r for r in reels if r.get("views") is not None]
        total_views = sum(r.get("views", 0) for r in posted_reels)
        total_likes = sum(r.get("likes", 0) for r in posted_reels)
        total_comments = sum(r.get("comments", 0) for r in posted_reels)
        total_shares = sum(r.get("shares", 0) for r in posted_reels)
        total_saves = sum(r.get("saves", 0) for r in posted_reels)

        avg_engagement = 0
        if total_views > 0:
            avg_engagement = (total_likes + total_comments + total_shares + total_saves) / total_views

        # Format breakdown
        format_counts = {}
        for r in reels:
            fmt = r.get("format", "unknown")
            format_counts[fmt] = format_counts.get(fmt, 0) + 1

        # Pick rate
        pick_rate = f"{posted / sent * 100:.0f}%" if sent > 0 else "N/A"

        lines = [
            f"📊 WEEKLY REPORT",
            f"{'━' * 30}",
            f"Generated: {generated}",
            f"Sent: {sent}",
            f"Posted: {posted} | Skipped: {skipped}",
            f"Pick rate: {pick_rate}",
            f"",
        ]

        if posted_reels:
            lines.extend([
                f"📈 PERFORMANCE ({len(posted_reels)} with data)",
                f"Views: {total_views:,}",
                f"Likes: {total_likes:,} | Comments: {total_comments:,}",
                f"Shares: {total_shares:,} | Saves: {total_saves:,}",
                f"Avg engagement: {avg_engagement:.2%}",
                f"",
            ])

        lines.append("📁 FORMATS")
        for fmt, count in sorted(format_counts.items(), key=lambda x: -x[1]):
            lines.append(f"  {fmt}: {count}")

        return "\n".join(lines)

    except Exception as e:
        return f"Report error: {e}"


def format_breakdown(days: int = 30) -> str:
    """Which format types perform best."""
    try:
        client = get_client()
        if not client:
            return "Analytics not configured."

        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()

        result = (
            client.table("reels")
            .select("format, status, views, likes, comments, shares, saves")
            .gte("created_at", cutoff)
            .execute()
        )
        reels = result.data or []
        if not reels:
            return "No data yet."

        # Group by format
        formats = {}
        for r in reels:
            fmt = r.get("format", "unknown")
            if fmt not in formats:
                formats[fmt] = {"total": 0, "posted": 0, "skipped": 0, "views": 0, "engagement": 0}
            formats[fmt]["total"] += 1
            if r.get("status") == "posted":
                formats[fmt]["posted"] += 1
            if r.get("status") == "skipped":
                formats[fmt]["skipped"] += 1
            if r.get("views"):
                formats[fmt]["views"] += r["views"]
                eng = (r.get("likes", 0) + r.get("comments", 0) +
                       r.get("shares", 0) + r.get("saves", 0))
                formats[fmt]["engagement"] += eng

        lines = [f"📁 FORMAT BREAKDOWN (last {days}d)", "━" * 30]
        for fmt, data in sorted(formats.items(), key=lambda x: -x[1]["posted"]):
            pick_rate = f"{data['posted'] / data['total'] * 100:.0f}%" if data["total"] > 0 else "N/A"
            eng_rate = f"{data['engagement'] / data['views']:.2%}" if data["views"] > 0 else "N/A"
            lines.append(
                f"\n{fmt}: {data['total']} generated, {data['posted']} posted\n"
                f"  Pick rate: {pick_rate} | Eng rate: {eng_rate}\n"
                f"  Views: {data['views']:,}"
            )

        return "\n".join(lines)

    except Exception as e:
        return f"Error: {e}"


def best_performing(limit: int = 10, days: int = 30) -> str:
    """Top reels by engagement rate."""
    try:
        client = get_client()
        if not client:
            return "Analytics not configured."

        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()

        result = (
            client.table("reels")
            .select("id, format, hook_text, views, likes, comments, shares, saves")
            .eq("status", "posted")
            .not_.is_("views", "null")
            .gte("created_at", cutoff)
            .order("views", desc=True)
            .limit(limit)
            .execute()
        )
        reels = result.data or []
        if not reels:
            return "No posted reels with performance data yet."

        lines = [f"🏆 TOP {limit} REELS (last {days}d)", "━" * 30]
        for i, r in enumerate(reels, 1):
            eng = (r.get("likes", 0) + r.get("comments", 0) +
                   r.get("shares", 0) + r.get("saves", 0))
            eng_rate = eng / r["views"] if r["views"] > 0 else 0
            hook = (r.get("hook_text") or "no hook")[:40].replace("\n", " ")
            lines.append(
                f"\n#{i} [{r['format']}] {r['views']:,} views | {eng_rate:.2%} eng\n"
                f"  \"{hook}...\"\n"
                f"  👍{r.get('likes',0)} 💬{r.get('comments',0)} "
                f"🔄{r.get('shares',0)} 📌{r.get('saves',0)}"
            )

        return "\n".join(lines)

    except Exception as e:
        return f"Error: {e}"


def competitor_report(days: int = 30) -> str:
    """What competitors are doing well."""
    try:
        client = get_client()
        if not client:
            return "Analytics not configured."

        # Get accounts
        accounts = (
            client.table("competitor_accounts")
            .select("id, username, category")
            .eq("is_active", True)
            .execute()
        ).data or []

        if not accounts:
            return "No competitors tracked yet. Use /comp add @username saas|meme"

        # Get their reels
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
        comp_reels = (
            client.table("competitor_reels")
            .select("*, competitor_accounts(username, category)")
            .gte("captured_at", cutoff)
            .order("engagement_rate", desc=True)
            .limit(20)
            .execute()
        ).data or []

        lines = [
            f"🔍 COMPETITOR REPORT (last {days}d)",
            "━" * 30,
            f"Tracking {len(accounts)} accounts | {len(comp_reels)} reels logged",
            "",
        ]

        if comp_reels:
            lines.append("🏆 TOP COMPETITOR REELS:")
            for r in comp_reels[:10]:
                acct = r.get("competitor_accounts", {})
                username = acct.get("username", "?")
                eng = f"{r.get('engagement_rate', 0):.2%}" if r.get("engagement_rate") else "?"
                hook = (r.get("hook_text") or "")[:35]
                lines.append(
                    f"  @{username} | {r.get('views', 0):,} views | {eng} eng\n"
                    f"    \"{hook}\" [{r.get('format_type', '?')}]"
                )
                if r.get("takeaway"):
                    lines.append(f"    💡 {r['takeaway'][:60]}")

        # Account summary
        lines.append("\n📋 TRACKED ACCOUNTS:")
        for a in accounts:
            cat_emoji = "🏢" if a["category"] == "saas" else "😂"
            lines.append(f"  {cat_emoji} @{a['username']} ({a['category']})")

        return "\n".join(lines)

    except Exception as e:
        return f"Error: {e}"


def advice_prompt() -> str:
    """Generate a structured data dump for Claude to analyze.

    The output is designed to be pasted into a Claude conversation
    to get content strategy advice.
    """
    try:
        client = get_client()
        if not client:
            return json.dumps({"error": "Analytics not configured"})

        # Our reels data
        our_reels = (
            client.table("reels")
            .select("format, status, hook_text, duration_seconds, screenshot_type, "
                    "clip_source, audio_track, views, likes, comments, shares, saves, "
                    "retention_rate, created_at")
            .order("created_at", desc=True)
            .limit(100)
            .execute()
        ).data or []

        # Competitor data
        comp_reels = (
            client.table("competitor_reels")
            .select("*, competitor_accounts(username, category)")
            .order("engagement_rate", desc=True)
            .limit(50)
            .execute()
        ).data or []

        # Summary stats
        posted = [r for r in our_reels if r.get("status") == "posted"]
        skipped = [r for r in our_reels if r.get("status") == "skipped"]
        with_data = [r for r in posted if r.get("views")]

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "summary": {
                "total_generated": len(our_reels),
                "total_posted": len(posted),
                "total_skipped": len(skipped),
                "pick_rate": f"{len(posted) / max(len(posted) + len(skipped), 1) * 100:.0f}%",
                "reels_with_performance_data": len(with_data),
            },
            "our_reels": our_reels,
            "competitor_reels": comp_reels,
            "request": (
                "Analyze this data and tell me: "
                "1) Which of our reel formats/hooks/durations perform best? "
                "2) What should we stop making? "
                "3) What are competitors doing that we should copy? "
                "4) Specific changes to make for the next batch of reels."
            ),
        }

        return json.dumps(report, indent=2, default=str)

    except Exception as e:
        return json.dumps({"error": str(e)})
