#!/usr/bin/env python3
"""viralreels — AI-powered comedy short-form video pipeline."""
from __future__ import annotations

import asyncio
import logging
import random
import sys
import tempfile
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

from dotenv import load_dotenv
load_dotenv()

app = typer.Typer(
    name="viralreels",
    help="AI-powered comedy short-form video pipeline.",
    add_completion=False,
)
console = Console()

logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
logger = logging.getLogger("viralreels")


def _pipeline(topic: str, style: str, cfg, yaml_cfg: dict, output_dir: Path, send_telegram: bool = True) -> Optional[dict]:
    """Run the full pipeline for a single topic. Returns result dict or None."""
    from viralreels.scripts import generate_script, script_to_voiceover_text
    from viralreels.quality import score_script
    from viralreels.tts import generate_voiceover
    from viralreels.broll import fetch_broll_clips
    from viralreels.music import get_music_track
    from viralreels.assembly import assemble_video
    from viralreels.export import export_formats, extract_thumbnail
    from viralreels.db import is_duplicate_topic, mark_topic_seen, log_run
    from viralreels.models import ReelJob
    import uuid

    if is_duplicate_topic(topic):
        console.print(f"  [yellow]Skipping duplicate topic:[/yellow] {topic[:60]}")
        return None

    job = ReelJob(topic=topic, style=style)
    console.print(f"\n[bold cyan]Job {job.id}[/bold cyan] | topic: [italic]{topic[:70]}[/italic]")

    voice_cfg = yaml_cfg.get("voice", {})
    quality_cfg = yaml_cfg.get("quality", {})
    max_attempts = quality_cfg.get("max_attempts", 3)

    script = None
    quality = None
    for attempt in range(1, max_attempts + 1):
        attempt_style = style if attempt == 1 else random.choice(yaml_cfg.get("style", {}).get("options", [style]))
        console.print(f"  [dim]Script attempt {attempt}/{max_attempts} (style: {attempt_style})[/dim]")
        script = generate_script(cfg.anthropic_api_key, topic, attempt_style, gemini_key=cfg.gemini_api_key)
        if not script:
            console.print("  [red]Script generation failed[/red]")
            continue

        console.print(f"  [green]Hook:[/green] {script.hook}")
        quality = score_script(cfg.anthropic_api_key, script, gemini_key=cfg.gemini_api_key)
        if quality:
            verdict = "[green]APPROVED[/green]" if quality.is_approved() else "[red]REJECTED[/red]"
            console.print(f"  Quality: humor={quality.humor}/10  cringe={quality.cringe_risk}/10  {verdict}")
            console.print(f"  [dim]{quality.notes}[/dim]")
            if quality.is_approved():
                break
        else:
            console.print("  [yellow]Quality gate unavailable, proceeding[/yellow]")
            break

    if not script:
        log_run(job.id, topic, style, "failed_script")
        return None

    # TTS
    console.print("  [dim]Generating voiceover...[/dim]", end=" ")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        audio_path = tmp.name

    narration = script_to_voiceover_text(script)
    audio_out, word_timestamps = generate_voiceover(
        narration, audio_path,
        api_key=cfg.elevenlabs_api_key,
        voice_id=voice_cfg.get("voice_id", "21m00Tcm4TlvDq8ikWAM"),
        model=voice_cfg.get("model", "eleven_turbo_v2_5"),
    )
    console.print("[green]done[/green]")

    # B-roll
    console.print(f"  [dim]Fetching B-roll: '{script.clip_search}'...[/dim]", end=" ")
    with tempfile.TemporaryDirectory() as tmp_dir:
        broll_paths = fetch_broll_clips(cfg.pexels_api_key, script.clip_search, count=6, tmp_dir=tmp_dir)
        console.print(f"[green]{len(broll_paths)} clips[/green]")

        # Music
        music_path = get_music_track(cfg.freesound_api_key, tmp_dir=tmp_dir)

        # Assemble
        output_dir.mkdir(parents=True, exist_ok=True)
        base_path = str(output_dir / f"{job.id}_reels.mp4")
        console.print("  [dim]Assembling video...[/dim]", end=" ")
        try:
            assemble_video(
                broll_paths, audio_out, word_timestamps, music_path,
                base_path,
                fps=yaml_cfg.get("video", {}).get("fps", 30),
                music_duck_db=yaml_cfg.get("video", {}).get("music_duck_db", -14),
            )
            console.print("[green]done[/green]")
        except Exception as e:
            console.print(f"[red]failed: {e}[/red]")
            log_run(job.id, topic, style, "failed_assembly")
            return None

    # Export formats
    console.print("  [dim]Exporting formats...[/dim]", end=" ")
    export_paths = export_formats(base_path, str(output_dir), job.id)
    console.print(f"[green]{len(export_paths)} formats[/green]")

    # Thumbnail
    thumb_path = str(output_dir / f"{job.id}_thumb.jpg")
    extract_thumbnail(base_path, thumb_path)

    # Mark topic seen
    mark_topic_seen(topic)
    log_run(
        job.id, topic, style, "completed",
        humor=quality.humor if quality else 0,
        cringe=quality.cringe_risk if quality else 0,
        output_path=base_path,
    )

    result = {
        "job_id": job.id,
        "topic": topic,
        "video_path": base_path,
        "export_paths": export_paths,
        "thumbnail": thumb_path,
        "script_summary": f"*{script.hook}*\n{' '.join(script.body_segments)}\n_{script.punchline}_",
        "quality_summary": (
            f"Humor: {quality.humor}/10 | Cringe: {quality.cringe_risk}/10\n_{quality.notes}_"
            if quality else "Quality gate skipped"
        ),
    }

    # Telegram
    if send_telegram and cfg.telegram_bot_token and cfg.telegram_chat_id:
        from viralreels.bot import send_for_review
        console.print("  [dim]Sending to Telegram for review...[/dim]", end=" ")
        try:
            asyncio.run(send_for_review(cfg.telegram_bot_token, cfg.telegram_chat_id, result))
            console.print("[green]done[/green]")
        except Exception as e:
            console.print(f"[yellow]Telegram send failed: {e}[/yellow]")

    return result


@app.command()
def generate(
    topic: Optional[str] = typer.Argument(None, help='Topic or vibe, e.g. "vibe coding"'),
    trend: bool = typer.Option(False, "--trend", help="Auto-pick top trending topic"),
    style: str = typer.Option("", "--style", help="Comedy style (see config.yaml)"),
    output: str = typer.Option("output/", "--output", help="Output directory"),
    no_telegram: bool = typer.Option(False, "--no-telegram", help="Skip Telegram review send"),
):
    """Generate a single comedy reel from a topic or trend."""
    from viralreels.config import get_settings, get_yaml
    from viralreels.trends import get_top_trends

    cfg = get_settings()
    yaml_cfg = get_yaml()

    if not cfg.anthropic_api_key and not cfg.gemini_api_key:
        console.print("[red]Error:[/red] Set ANTHROPIC_API_KEY or GEMINI_API_KEY in .env")
        raise typer.Exit(1)

    if trend or not topic:
        console.print("[dim]Fetching trending topics...[/dim]")
        topics = get_top_trends(cfg, yaml_cfg)
        if topics:
            topic = topics[0]
            console.print(f"[cyan]Top trend:[/cyan] {topic}")
        else:
            topic = topic or "developers vs. production deployments"
            console.print(f"[yellow]No trends found, using:[/yellow] {topic}")

    chosen_style = style or yaml_cfg.get("style", {}).get("default", "self-aware dev humor")

    console.print(Panel(
        f"[bold]viralreels[/bold] — generating reel\nTopic: [cyan]{topic}[/cyan]\nStyle: [green]{chosen_style}[/green]"
    ))

    result = _pipeline(topic, chosen_style, cfg, yaml_cfg, Path(output), send_telegram=not no_telegram)
    if result:
        console.print(f"\n[bold green]Done![/bold green] Reel saved to: {result['video_path']}")
    else:
        console.print("\n[red]Pipeline failed.[/red]")
        raise typer.Exit(1)


@app.command()
def batch(
    count: int = typer.Option(5, "--count", help="Number of reels to generate"),
    trend: bool = typer.Option(True, "--trend/--no-trend", help="Use trending topics (default: yes)"),
    style: str = typer.Option("", "--style", help="Comedy style override"),
    output: str = typer.Option("output/", "--output", help="Output directory"),
    topics_file: Optional[str] = typer.Option(None, "--topics-file", help="File with one topic per line"),
):
    """Queue multiple reels for Telegram review."""
    from viralreels.config import get_settings, get_yaml
    from viralreels.trends import get_top_trends

    cfg = get_settings()
    yaml_cfg = get_yaml()

    if not cfg.anthropic_api_key and not cfg.gemini_api_key:
        console.print("[red]Error:[/red] Set ANTHROPIC_API_KEY or GEMINI_API_KEY in .env")
        raise typer.Exit(1)

    # Collect topics
    topics: list[str] = []
    if topics_file and Path(topics_file).exists():
        topics = [line.strip() for line in Path(topics_file).read_text().splitlines() if line.strip()]
    if trend or not topics:
        console.print("[dim]Fetching trending topics...[/dim]")
        trend_topics = get_top_trends(cfg, yaml_cfg)
        topics = (trend_topics + topics)[:count]

    if len(topics) < count:
        fallbacks = [
            "developers arguing about tabs vs spaces in 2025",
            "AI replacing junior devs", "10x engineer energy",
            "when the tests pass on local but fail in prod",
            "senior dev reviewing a junior's first PR",
        ]
        topics += fallbacks[: count - len(topics)]

    topics = topics[:count]
    chosen_style = style or yaml_cfg.get("style", {}).get("default", "self-aware dev humor")

    console.print(Panel(f"[bold]viralreels batch[/bold] — {count} reels\nStyle: {chosen_style}"))

    results = []
    for i, t in enumerate(topics, 1):
        console.print(f"\n[bold]Reel {i}/{len(topics)}[/bold]")
        r = _pipeline(t, chosen_style, cfg, yaml_cfg, Path(output), send_telegram=True)
        if r:
            results.append(r)

    console.print(f"\n[bold green]Batch complete: {len(results)}/{len(topics)} reels generated.[/bold green]")


@app.command()
def bot():
    """Start the Telegram review bot daemon."""
    from viralreels.config import get_settings
    from viralreels.bot import run_bot

    cfg = get_settings()
    if not cfg.telegram_bot_token:
        console.print("[red]Error:[/red] TELEGRAM_BOT_TOKEN not set in .env")
        raise typer.Exit(1)
    if not cfg.telegram_chat_id:
        console.print("[red]Error:[/red] TELEGRAM_CHAT_ID not set in .env")
        raise typer.Exit(1)

    console.print(Panel(
        "[bold]viralreels review bot[/bold]\nListening for Telegram commands...\nSend /start or /next in your Telegram chat."
    ))
    run_bot(cfg.telegram_bot_token, cfg.telegram_chat_id)


if __name__ == "__main__":
    app()
