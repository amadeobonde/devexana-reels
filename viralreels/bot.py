from __future__ import annotations
import asyncio
import logging
import os
import tempfile
from pathlib import Path
from typing import Optional, Callable
import json

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaDocument
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

logger = logging.getLogger(__name__)

APPROVED_DIR = Path("output")
QUEUE_FILE = Path("review_queue.json")


def load_queue() -> list[dict]:
    if not QUEUE_FILE.exists():
        return []
    try:
        return json.loads(QUEUE_FILE.read_text())
    except Exception:
        return []


def save_queue(queue: list[dict]) -> None:
    QUEUE_FILE.write_text(json.dumps(queue, indent=2))


def push_to_queue(item: dict) -> None:
    q = load_queue()
    q.append(item)
    save_queue(q)


def pop_from_queue() -> Optional[dict]:
    q = load_queue()
    if not q:
        return None
    item = q.pop(0)
    save_queue(q)
    return item


async def send_review_item(bot, chat_id: str, item: dict) -> None:
    """Send a reel for review with approve/regenerate/skip buttons."""
    video_path = item.get("video_path", "")
    script_text = item.get("script_summary", "")
    quality_text = item.get("quality_summary", "")
    job_id = item.get("job_id", "?")

    caption = f"Job `{job_id}`\n\n{script_text}\n\n{quality_text}"

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Approve", callback_data=f"approve:{job_id}"),
            InlineKeyboardButton("Regenerate", callback_data=f"regen:{job_id}"),
            InlineKeyboardButton("Skip", callback_data=f"skip:{job_id}"),
        ]
    ])

    if video_path and Path(video_path).exists():
        with open(video_path, "rb") as f:
            await bot.send_document(
                chat_id=chat_id,
                document=f,
                caption=caption,
                parse_mode="Markdown",
                reply_markup=keyboard,
            )
    else:
        await bot.send_message(
            chat_id=chat_id,
            text=caption + "\n\nVideo file not found",
            parse_mode="Markdown",
            reply_markup=keyboard,
        )


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data or ""
    action, _, job_id = data.partition(":")

    if action == "approve":
        APPROVED_DIR.mkdir(exist_ok=True)
        await query.edit_message_caption(f"Approved — job `{job_id}` saved to output/", parse_mode="Markdown")
        logger.info("Approved job %s", job_id)
    elif action == "regen":
        await query.edit_message_caption(f"Queued for regeneration — job `{job_id}`", parse_mode="Markdown")
        logger.info("Regenerate requested for job %s", job_id)
    elif action == "skip":
        await query.edit_message_caption(f"Skipped — job `{job_id}`", parse_mode="Markdown")
        logger.info("Skipped job %s", job_id)


async def handle_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "*viralreels review bot*\n\nSend videos here for review. Use `python main.py batch` to queue videos.",
        parse_mode="Markdown",
    )


async def handle_next(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    item = pop_from_queue()
    if not item:
        await update.message.reply_text("Queue is empty.")
        return
    await send_review_item(context.bot, str(update.effective_chat.id), item)


def run_bot(token: str, chat_id: str) -> None:
    """Start the Telegram review bot daemon."""
    app = (
        Application.builder()
        .token(token)
        .build()
    )
    app.add_handler(CommandHandler("start", handle_start))
    app.add_handler(CommandHandler("next", handle_next))
    app.add_handler(CallbackQueryHandler(handle_callback))

    logger.info("Review bot started. Send /next to review queued reels.")
    app.run_polling(drop_pending_updates=True)


async def send_for_review(token: str, chat_id: str, item: dict) -> None:
    """One-shot: send a single item for review (used from pipeline)."""
    app = Application.builder().token(token).build()
    async with app:
        await send_review_item(app.bot, chat_id, item)
