from __future__ import annotations
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional
import yaml
from pathlib import Path


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: str = ""
    gemini_api_key: str = ""
    elevenlabs_api_key: str = ""
    pexels_api_key: str = ""
    freesound_api_key: str = ""
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_user_agent: str = "viralreels/0.1.0"
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""


def load_yaml_config(path: str = "config.yaml") -> dict:
    p = Path(path)
    if not p.exists():
        return {}
    return yaml.safe_load(p.read_text()) or {}


_settings: Optional[Settings] = None
_yaml: Optional[dict] = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def get_yaml() -> dict:
    global _yaml
    if _yaml is None:
        _yaml = load_yaml_config()
    return _yaml
