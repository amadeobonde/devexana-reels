from __future__ import annotations
from pydantic import BaseModel, Field, computed_field
from typing import Optional
from datetime import datetime
import uuid


class WordTimestamp(BaseModel):
    word: str
    start: float   # seconds
    end: float


class Caption(BaseModel):
    text: str
    start: float
    end: float


class Script(BaseModel):
    hook: str
    body_segments: list[str]
    punchline: str
    captions: list[Caption]
    style: str
    topic: str
    clip_search: str   # Pexels search query for B-roll
    cta: Optional[str] = None


class QualityScore(BaseModel):
    humor: int = Field(ge=1, le=10)
    cringe_risk: int = Field(ge=1, le=10)
    recruiter_safe: bool
    notes: str

    def is_approved(self) -> bool:
        return self.humor >= 6 and self.cringe_risk <= 7


class ReelJob(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    topic: str
    style: str
    script: Optional[Script] = None
    quality: Optional[QualityScore] = None
    status: str = "pending"
    created_at: datetime = Field(default_factory=datetime.now)
    output_paths: dict[str, str] = Field(default_factory=dict)
    attempt: int = 0
