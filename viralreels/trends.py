from __future__ import annotations
import logging
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class Trend:
    topic: str
    score: float
    source: str
    url: str = ""


def fetch_google_trends(timeframe: str = "now 1-d") -> list[Trend]:
    try:
        from pytrends.request import TrendReq
        pt = TrendReq(hl="en-US", tz=360, timeout=(10, 25))
        trending = pt.trending_searches(pn="united_states")
        results = []
        for i, row in trending.iterrows():
            topic = str(row[0])
            score = max(1.0, 100.0 - i * 2)
            results.append(Trend(topic=topic, score=score, source="google_trends"))
        return results[:20]
    except Exception as e:
        logger.warning("Google Trends fetch failed: %s", e)
        return []


def fetch_reddit_trends(client_id: str, client_secret: str, user_agent: str,
                        subreddits: list[str], limit: int = 50) -> list[Trend]:
    if not client_id or not client_secret:
        logger.warning("Reddit credentials not set — skipping Reddit trends")
        return []
    try:
        import praw
        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent,
        )
        results = []
        for sub in subreddits:
            try:
                for post in reddit.subreddit(sub).hot(limit=limit):
                    if post.score < 100:
                        continue
                    results.append(Trend(
                        topic=post.title,
                        score=float(post.score),
                        source=f"reddit/r/{sub}",
                        url=f"https://reddit.com{post.permalink}",
                    ))
            except Exception as e:
                logger.warning("r/%s failed: %s", sub, e)
        results.sort(key=lambda t: t.score, reverse=True)
        return results[:30]
    except Exception as e:
        logger.warning("Reddit fetch failed: %s", e)
        return []


def score_for_dev_audience(trend: Trend) -> float:
    """Boost score for tech/dev-relevant topics."""
    dev_keywords = [
        "ai", "gpt", "openai", "python", "javascript", "typescript", "rust",
        "golang", "startup", "vc", "funding", "layoff", "tech", "google",
        "apple", "microsoft", "meta", "x.com", "twitter", "coding", "dev",
        "engineer", "software", "bug", "deploy", "kubernetes", "docker",
        "leetcode", "interview", "job", "remote", "github", "linux",
    ]
    text = (trend.topic + " " + trend.source).lower()
    boost = sum(2.0 for kw in dev_keywords if kw in text)
    return trend.score + boost * 10


def get_top_trends(settings, yaml_cfg: dict) -> list[str]:
    """Fetch and rank trends from all sources. Returns list of topic strings."""
    cfg = yaml_cfg.get("trends", {})
    subreddits = cfg.get("subreddits", ["ProgrammerHumor", "memes"])
    reddit_limit = cfg.get("reddit_limit", 50)
    timeframe = cfg.get("google_timeframe", "now 1-d")

    all_trends: list[Trend] = []
    all_trends.extend(fetch_google_trends(timeframe))
    all_trends.extend(fetch_reddit_trends(
        settings.reddit_client_id, settings.reddit_client_secret,
        settings.reddit_user_agent, subreddits, reddit_limit,
    ))

    scored = sorted(all_trends, key=score_for_dev_audience, reverse=True)
    seen = set()
    unique = []
    for t in scored:
        key = t.topic.lower()[:40]
        if key not in seen:
            seen.add(key)
            unique.append(t.topic)
    return unique[:10]
