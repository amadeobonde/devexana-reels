from __future__ import annotations
import json
import logging
import re
from typing import Optional
import anthropic

from viralreels.models import Script, QualityScore

logger = logging.getLogger(__name__)

QUALITY_SYSTEM = "You are a comedy content quality reviewer. Be honest and specific. Return ONLY valid JSON."

QUALITY_PROMPT = """Score this short-form video script for a dev/tech comedy audience:

HOOK: {hook}
BODY: {body}
PUNCHLINE: {punchline}
STYLE: {style}

Return JSON:
{{
  "humor": <1-10 integer>,
  "cringe_risk": <1-10 integer>,
  "recruiter_safe": <true|false>,
  "notes": "<one sentence: what works, what to fix>"
}}

Scoring:
- humor: 1=not funny, 10=guaranteed laugh. Penalize if the joke is obvious or overused.
- cringe_risk: 1=clean, 10=cringeworthy. Penalize corporate buzzwords, forced slang, tryhard references.
- recruiter_safe: false only if NSFW, discriminatory, or company-reputation-risk.
"""


def score_script(api_key: str, script: Script) -> Optional[QualityScore]:
    client = anthropic.Anthropic(api_key=api_key)
    body = " | ".join(script.body_segments)
    prompt = QUALITY_PROMPT.format(
        hook=script.hook, body=body, punchline=script.punchline, style=script.style
    )
    try:
        msg = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=512,
            system=QUALITY_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = msg.content[0].text.strip()
        if "```" in raw:
            match = re.search(r"```(?:json)?\s*([\s\S]*?)```", raw)
            if match:
                raw = match.group(1).strip()
        data = json.loads(raw)
        return QualityScore(
            humor=int(data["humor"]),
            cringe_risk=int(data["cringe_risk"]),
            recruiter_safe=bool(data["recruiter_safe"]),
            notes=str(data.get("notes", "")),
        )
    except Exception as e:
        logger.error("Quality gate failed: %s", e)
        return None
