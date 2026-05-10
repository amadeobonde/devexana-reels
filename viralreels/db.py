from __future__ import annotations
from sqlite_utils import Database
from pathlib import Path
from datetime import datetime


DB_PATH = Path("viralreels.db")


def get_db() -> Database:
    db = Database(DB_PATH)
    if "runs" not in db.table_names():
        db["runs"].create({
            "id": str,
            "topic": str,
            "style": str,
            "status": str,
            "humor_score": int,
            "cringe_score": int,
            "output_path": str,
            "created_at": str,
        }, pk="id")
    if "seen_topics" not in db.table_names():
        db["seen_topics"].create({
            "topic_hash": str,
            "topic": str,
            "seen_at": str,
        }, pk="topic_hash")
    return db


def is_duplicate_topic(topic: str) -> bool:
    import hashlib
    h = hashlib.md5(topic.lower().strip().encode()).hexdigest()
    db = get_db()
    return db["seen_topics"].count_where("topic_hash = ?", [h]) > 0


def mark_topic_seen(topic: str) -> None:
    import hashlib
    h = hashlib.md5(topic.lower().strip().encode()).hexdigest()
    db = get_db()
    db["seen_topics"].insert({"topic_hash": h, "topic": topic, "seen_at": datetime.now().isoformat()}, replace=True)


def log_run(job_id: str, topic: str, style: str, status: str,
            humor: int = 0, cringe: int = 0, output_path: str = "") -> None:
    db = get_db()
    db["runs"].insert({
        "id": job_id,
        "topic": topic,
        "style": style,
        "status": status,
        "humor_score": humor,
        "cringe_score": cringe,
        "output_path": output_path,
        "created_at": datetime.now().isoformat(),
    }, replace=True)
