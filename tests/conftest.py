"""Shared pytest fixtures."""

from __future__ import annotations

import pytest


@pytest.fixture
def sample_matches_response() -> dict:
    """Minimal football-data.org /matches response."""
    return {
        "matches": [
            {
                "id": 1001,
                "matchday": 1,
                "utcDate": "2022-08-06T11:30:00Z",
                "status": "FINISHED",
                "homeTeam": {"id": 57, "name": "Arsenal FC"},
                "awayTeam": {"id": 328, "name": "Crystal Palace FC"},
                "score": {
                    "fullTime": {"home": 2, "away": 0},
                    "halfTime": {"home": 1, "away": 0},
                },
            },
            {
                "id": 1002,
                "matchday": 1,
                "utcDate": "2022-08-07T13:00:00Z",
                "status": "FINISHED",
                "homeTeam": {"id": 65, "name": "Manchester City FC"},
                "awayTeam": {"id": 64, "name": "West Ham United FC"},
                "score": {
                    "fullTime": {"home": 2, "away": 0},
                    "halfTime": {"home": 1, "away": 0},
                },
            },
        ]
    }


@pytest.fixture
def sample_standings_response() -> dict:
    return {
        "standings": [
            {
                "type": "TOTAL",
                "table": [
                    {
                        "position": 1,
                        "team": {"id": 57, "name": "Arsenal FC"},
                        "playedGames": 38,
                        "won": 26,
                        "draw": 6,
                        "lost": 6,
                        "goalsFor": 88,
                        "goalsAgainst": 43,
                        "goalDifference": 45,
                        "points": 84,
                        "form": "WWDWW",
                    }
                ],
            }
        ]
    }


@pytest.fixture
def sample_scorers_response() -> dict:
    return {
        "scorers": [
            {
                "player": {"id": 7723, "name": "Erling Haaland", "nationality": "Norway", "position": "CENTRE_FORWARD"},
                "team": {"id": 65, "name": "Manchester City FC"},
                "goals": 36,
                "assists": 8,
                "penalties": 5,
                "playedMatches": 35,
            }
        ]
    }


@pytest.fixture
def sample_understat_results() -> list:
    return [
        {
            "id": "10001",
            "datetime": "2022-08-06 12:30:00",
            "h": {"title": "Arsenal"},
            "a": {"title": "Crystal Palace"},
            "goals": {"h": "2", "a": "0"},
            "xG": {"h": "1.85", "a": "0.72"},
        }
    ]


@pytest.fixture
def sample_understat_players() -> list:
    return [
        {
            "id": "8260",
            "player_name": "Erling Haaland",
            "team_title": "Manchester City",
            "position": "F S",
            "games": "35",
            "time": "2952",
            "goals": "36",
            "assists": "8",
            "shots": "142",
            "key_passes": "25",
            "yellow_cards": "3",
            "red_cards": "0",
            "xG": "28.43",
            "xA": "4.12",
            "xGChain": "32.10",
            "xGBuildup": "4.23",
            "npg": "31",
            "npxG": "23.88",
        }
    ]
