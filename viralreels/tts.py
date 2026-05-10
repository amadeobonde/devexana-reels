from __future__ import annotations
import base64
import logging
import tempfile
import wave
from pathlib import Path
from typing import Optional

from viralreels.models import WordTimestamp

logger = logging.getLogger(__name__)


def tts_elevenlabs(
    api_key: str, text: str, voice_id: str, model: str, output_path: str
) -> tuple[str, list[WordTimestamp]]:
    """Returns (wav_path, word_timestamps). Raises on failure."""
    from elevenlabs.client import ElevenLabs

    client = ElevenLabs(api_key=api_key)
    response = client.text_to_speech.convert_with_timestamps(
        voice_id=voice_id,
        text=text,
        model_id=model,
        output_format="pcm_22050",
    )

    audio_bytes = base64.b64decode(response.audio_base64)

    # Write PCM to WAV
    with wave.open(output_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(22050)
        wf.writeframes(audio_bytes)

    # Build word-level timestamps from character alignment
    timestamps: list[WordTimestamp] = []
    if response.alignment:
        chars = response.alignment.characters or []
        starts = response.alignment.character_start_times_seconds or []
        ends = response.alignment.character_end_times_seconds or []

        word = ""
        word_start = 0.0
        word_end = 0.0
        for c, s, e in zip(chars, starts, ends):
            if c == " " or c == "\n":
                if word.strip():
                    timestamps.append(WordTimestamp(word=word.strip(), start=word_start, end=word_end))
                word = ""
            else:
                if not word:
                    word_start = s
                word += c
                word_end = e
        if word.strip():
            timestamps.append(WordTimestamp(word=word.strip(), start=word_start, end=word_end))

    return output_path, timestamps


def tts_pyttsx3(text: str, output_path: str) -> tuple[str, list[WordTimestamp]]:
    """Fallback TTS — no real timestamps, estimates by word count."""
    import pyttsx3

    engine = pyttsx3.init()
    engine.setProperty("rate", 160)
    engine.save_to_file(text, output_path)
    engine.runAndWait()

    # Estimate timestamps: 160 words/min => ~0.375s/word
    words = text.split()
    sec_per_word = 60 / 160
    timestamps = []
    t = 0.0
    for w in words:
        timestamps.append(WordTimestamp(word=w, start=t, end=t + sec_per_word * 0.9))
        t += sec_per_word
    return output_path, timestamps


def generate_voiceover(
    text: str,
    output_path: str,
    api_key: str = "",
    voice_id: str = "21m00Tcm4TlvDq8ikWAM",
    model: str = "eleven_turbo_v2_5",
) -> tuple[str, list[WordTimestamp]]:
    """Generate voiceover. Falls back to pyttsx3 if no ElevenLabs key."""
    if api_key:
        try:
            return tts_elevenlabs(api_key, text, voice_id, model, output_path)
        except Exception as e:
            logger.warning("ElevenLabs TTS failed, falling back to pyttsx3: %s", e)
    return tts_pyttsx3(text, output_path)
