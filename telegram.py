"""Telegram bot client for sending generated reels."""

import logging
from pathlib import Path
from typing import Optional

import requests

logger = logging.getLogger(__name__)

TELEGRAM_API = "https://api.telegram.org/bot{token}"


def send_message(token: str, chat_id: str, text: str) -> bool:
    """Send a text message via Telegram."""
    try:
        resp = requests.post(
            f"{TELEGRAM_API.format(token=token)}/sendMessage",
            data={"chat_id": chat_id, "text": text, "parse_mode": "HTML"},
            timeout=15,
        )
        resp.raise_for_status()
        return resp.json().get("ok", False)
    except requests.RequestException as e:
        logger.warning("Telegram sendMessage failed: %s", e)
        return False


def send_document(token: str, chat_id: str, file_path: str, caption: Optional[str] = None) -> bool:
    """Send a file as document via Telegram (preserves 9:16 — no letterboxing)."""
    path = Path(file_path)
    if not path.is_file():
        logger.warning("File not found: %s", file_path)
        return False

    try:
        with open(path, "rb") as f:
            data = {"chat_id": chat_id}
            if caption:
                data["caption"] = caption[:1024]
            resp = requests.post(
                f"{TELEGRAM_API.format(token=token)}/sendDocument",
                data=data,
                files={"document": (path.name, f, "video/mp4")},
                timeout=120,
            )
        resp.raise_for_status()
        return resp.json().get("ok", False)
    except requests.RequestException as e:
        logger.warning("Telegram sendDocument failed: %s", e)
        return False


def send_video(token: str, chat_id: str, video_path: str, caption: Optional[str] = None) -> bool:
    """Send a video file via Telegram. NOTE: Use send_document for 9:16 reels to avoid letterboxing."""
    path = Path(video_path)
    if not path.is_file():
        logger.warning("Video file not found: %s", video_path)
        return False

    try:
        with open(path, "rb") as f:
            data = {"chat_id": chat_id}
            if caption:
                # Telegram caption limit is 1024 chars
                data["caption"] = caption[:1024]
            resp = requests.post(
                f"{TELEGRAM_API.format(token=token)}/sendVideo",
                data=data,
                files={"video": (path.name, f, "video/mp4")},
                timeout=120,
            )
        resp.raise_for_status()
        return resp.json().get("ok", False)
    except requests.RequestException as e:
        logger.warning("Telegram sendVideo failed: %s", e)
        return False


def send_reel(token: str, chat_id: str, video_path: str, caption_path: str) -> bool:
    """Send a standard reel video with its caption via Telegram (sendVideo)."""
    caption = None
    cap_file = Path(caption_path)
    if cap_file.is_file():
        caption = cap_file.read_text(encoding="utf-8").strip()

    if caption and len(caption) <= 1024:
        return send_video(token, chat_id, video_path, caption)
    else:
        ok = send_video(token, chat_id, video_path, None)
        if ok and caption:
            send_message(token, chat_id, caption)
        return ok


def send_montage(token: str, chat_id: str, video_path: str, caption_path: str) -> bool:
    """Send a montage reel via sendDocument (preserves 9:16 — no letterboxing)."""
    caption = None
    cap_file = Path(caption_path)
    if cap_file.is_file():
        caption = cap_file.read_text(encoding="utf-8").strip()

    if caption and len(caption) <= 1024:
        return send_document(token, chat_id, video_path, caption)
    else:
        ok = send_document(token, chat_id, video_path, None)
        if ok and caption:
            send_message(token, chat_id, caption)
        return ok
