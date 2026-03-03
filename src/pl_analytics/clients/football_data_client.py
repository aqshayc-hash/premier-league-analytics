"""football-data.org REST API client — Premier League data."""

from __future__ import annotations

import logging
from typing import Any

import requests

logger = logging.getLogger(__name__)

BASE_URL = "https://api.football-data.org/v4"
PL_CODE = "PL"
DEFAULT_TIMEOUT = 30


class FootballDataClient:
    """Thin wrapper around the football-data.org v4 API."""

    def __init__(self, api_key: str) -> None:
        self._session = requests.Session()
        self._session.headers.update({"X-Auth-Token": api_key})

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        url = f"{BASE_URL}{path}"
        logger.debug("GET %s params=%s", url, params)
        response = self._session.get(url, params=params, timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
        return response.json()

    def get_matches(self, season: str) -> list[dict[str, Any]]:
        """Return all Premier League matches for the given season start year."""
        data = self._get(f"/competitions/{PL_CODE}/matches", params={"season": season})
        return data.get("matches", [])

    def get_standings(self, season: str) -> list[dict[str, Any]]:
        """Return standings table for the given season."""
        data = self._get(f"/competitions/{PL_CODE}/standings", params={"season": season})
        standings = data.get("standings", [])
        # standings is a list of tables; the first entry is the TOTAL table
        total_table = next(
            (s for s in standings if s.get("type") == "TOTAL"),
            standings[0] if standings else {},
        )
        return total_table.get("table", [])

    def get_scorers(self, season: str, limit: int = 50) -> list[dict[str, Any]]:
        """Return top scorers for the season."""
        data = self._get(
            f"/competitions/{PL_CODE}/scorers",
            params={"season": season, "limit": limit},
        )
        return data.get("scorers", [])
