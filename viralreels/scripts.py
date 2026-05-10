from __future__ import annotations
import json
import logging
import re
from typing import Optional

from viralreels.models import Script, Caption

logger = logging.getLogger(__name__)

STYLE_PROMPTS = {
    "self-aware dev humor": "You're a developer who finds their own job absurd. Dry, self-deprecating, knowing winks at the audience.",
    "tech bro satire": "You're satirizing Silicon Valley culture — buzzwords, hustle culture, VC-speak, disruption theater.",
    "absurdist": "Pure absurdist comedy. Logic breaks down, escalation to surreal territory. Don't explain the joke.",
    "deadpan explainer": "Explain something tech-related in a completely flat, deadpan tone that becomes comedy through understatement.",
}

SCRIPT_SYSTEM = """You are a viral short-form video scriptwriter specializing in tech/dev comedy.
Write punchy 25-30 second scripts. Every word earns its place.
Return ONLY valid JSON, no prose."""

SCRIPT_PROMPT = """Write a 25-30 second comedy reel script about: {topic}

Style: {style}
Style guidance: {style_guide}

Return JSON:
{{
  "hook": "opening line (3 seconds, must be grabby — a question, bold claim, or surprising statement)",
  "body_segments": ["segment 1", "segment 2", "segment 3"],
  "punchline": "final payoff line — the hard laugh",
  "style": "{style}",
  "topic": "{topic}",
  "clip_search": "3-word Pexels search query for relevant B-roll footage",
  "cta": "optional 1-line call to action (or null)",
  "captions": []
}}

IMPORTANT: captions must always be an empty array []. Do not add any strings to it.

Rules:
- hook must be < 8 words, punchy, stops the scroll
- body_segments: 2-4 short segments, each under 15 words
- punchline: the unexpected twist or hard close
- clip_search: generic enough to find results (e.g. "stressed office worker" not "developer crying")
- NO corporate speak, NO adverbs, NO "epic" or "incredible"
"""


def _parse_script(raw: str, topic: str, style: str) -> Optional[Script]:
    if "```" in raw:
        match = re.search(r"```(?:json)?\s*([\s\S]*?)```", raw)
        if match:
            raw = match.group(1).strip()
    # Strip trailing commas before ] or } (common Gemini issue)
    raw = re.sub(r",\s*([}\]])", r"\1", raw)
    data = json.loads(raw)
    # Captions are generated from TTS timestamps — ignore whatever the LLM returned
    return Script(
        hook=data["hook"],
        body_segments=data.get("body_segments", []),
        punchline=data["punchline"],
        captions=[],
        style=data.get("style", style),
        topic=data.get("topic", topic),
        clip_search=data.get("clip_search", topic),
        cta=data.get("cta"),
    )


def _generate_with_claude(api_key: str, prompt: str, topic: str, style: str) -> Optional[Script]:
    import anthropic
    client = anthropic.Anthropic(api_key=api_key)
    msg = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=1024,
        system=SCRIPT_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    return _parse_script(msg.content[0].text.strip(), topic, style)


def _generate_with_gemini(api_key: str, prompt: str, topic: str, style: str) -> Optional[Script]:
    import httpx
    full_prompt = SCRIPT_SYSTEM + "\n\n" + prompt
    r = httpx.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
        json={"contents": [{"parts": [{"text": full_prompt}]}]},
        timeout=30,
    )
    r.raise_for_status()
    raw = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    return _parse_script(raw, topic, style)


def generate_script(
    anthropic_key: str, topic: str, style: str = "self-aware dev humor", gemini_key: str = ""
) -> Optional[Script]:
    style_guide = STYLE_PROMPTS.get(style, STYLE_PROMPTS["self-aware dev humor"])
    prompt = SCRIPT_PROMPT.format(topic=topic, style=style, style_guide=style_guide)

    if anthropic_key:
        try:
            return _generate_with_claude(anthropic_key, prompt, topic, style)
        except Exception as e:
            logger.warning("Claude script failed, trying Gemini: %s", e)

    if gemini_key:
        try:
            return _generate_with_gemini(gemini_key, prompt, topic, style)
        except Exception as e:
            logger.error("Gemini script failed: %s", e)

    return None


def script_to_voiceover_text(script: Script) -> str:
    parts = [script.hook] + script.body_segments + [script.punchline]
    if script.cta:
        parts.append(script.cta)
    return "  ".join(parts)
