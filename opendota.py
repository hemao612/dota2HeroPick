"""OpenDota API client for Dota 2 hero and player data."""

import time
from typing import Any

import requests

BASE_URL = "https://api.opendota.com/api"
RATE_LIMIT_DELAY = 1.0  # seconds between requests (no API key: be conservative)


def _get(path: str, params: dict | None = None) -> Any:
    """Make GET request to OpenDota API with rate limiting."""
    url = f"{BASE_URL}{path}"
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    time.sleep(RATE_LIMIT_DELAY)
    return resp.json()


def _post(path: str) -> Any:
    """Make POST request to OpenDota API (e.g. refresh)."""
    url = f"{BASE_URL}{path}"
    resp = requests.post(url, timeout=30)
    # 202 = accepted, 200 = ok
    if resp.status_code not in (200, 202):
        resp.raise_for_status()
    time.sleep(RATE_LIMIT_DELAY)
    return resp.json() if resp.content else None


def get_hero_stats() -> list[dict]:
    """Get hero stats including win rates by rank (latest patch)."""
    return _get("/heroStats")


def get_heroes() -> list[dict]:
    """Get hero list with names and roles."""
    return _get("/heroes")


def get_hero_matchups(hero_id: int) -> list[dict]:
    """Get matchup data for a hero (counters: heroes this hero wins/loses against)."""
    return _get(f"/heroes/{hero_id}/matchups")


def get_player_heroes(
    account_id: int, limit: int = 500, date: int | None = None
) -> list[dict]:
    """Get heroes played by a player with games, wins, etc.
    date: optional days previous (e.g. 90 = last 90 days) for recent stats."""
    params: dict[str, int] = {"limit": limit}
    if date is not None:
        params["date"] = date
    return _get(f"/players/{account_id}/heroes", params)


def get_player_profile(account_id: int) -> dict | None:
    """Get full player data (profile + aliases). Use for personaname/aliases fallback."""
    try:
        return _get(f"/players/{account_id}")
    except Exception:
        return None


def refresh_player(account_id: int) -> bool:
    """Trigger OpenDota to refresh player profile from Steam. Returns True if request succeeded."""
    try:
        _post(f"/players/{account_id}/refresh")
        return True
    except Exception:
        return False
