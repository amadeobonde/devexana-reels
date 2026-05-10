"""Supabase client singleton."""

import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

_client = None


def get_client():
    """Get or create the Supabase client. Returns None if not configured."""
    global _client
    if _client is not None:
        return _client

    url = os.getenv("SUPABASE_URL", "").strip()
    key = os.getenv("SUPABASE_KEY", "").strip()

    if not url or not key:
        return None

    try:
        from supabase import create_client
        _client = create_client(url, key)
        return _client
    except Exception:
        return None
