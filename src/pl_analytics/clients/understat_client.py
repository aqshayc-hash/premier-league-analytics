"""Async understat client wrapper for xG data."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import aiohttp
import understat

logger = logging.getLogger(__name__)

LEAGUE = "EPL"


class UnderstatClient:
    """Synchronous facade over the async understat library."""

    def get_league_xg(self, season: str) -> list[dict[str, Any]]:
        """Fetch all match-level xG data for an EPL season.

        Args:
            season: Start year of the season, e.g. "2022" for 2022/23.

        Returns:
            List of match dicts with xG fields.
        """
        return asyncio.run(self._async_get_league_results(season))

    def get_league_players(self, season: str) -> list[dict[str, Any]]:
        """Fetch all player-level xG stats for an EPL season."""
        return asyncio.run(self._async_get_league_players(season))

    async def _async_get_league_results(self, season: str) -> list[dict[str, Any]]:
        async with aiohttp.ClientSession() as session:
            client = understat.Understat(session)
            results = await client.get_league_results(LEAGUE, season)
            return list(results)

    async def _async_get_league_players(self, season: str) -> list[dict[str, Any]]:
        async with aiohttp.ClientSession() as session:
            client = understat.Understat(session)
            players = await client.get_league_players(LEAGUE, season)
            return list(players)
