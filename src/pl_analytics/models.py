from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class Match(BaseModel):
    match_id: int
    season: str
    gameweek: Optional[int] = None
    match_date: Optional[date] = None
    home_team: str
    away_team: str
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    status: str = "SCHEDULED"
    competition: str = "PL"


class Standing(BaseModel):
    season: str
    position: int
    team_id: int
    team_name: str
    played: int
    won: int
    drawn: int
    lost: int
    goals_for: int
    goals_against: int
    goal_difference: int
    points: int
    form: Optional[str] = None


class Scorer(BaseModel):
    season: str
    player_id: int
    player_name: str
    team_name: str
    nationality: Optional[str] = None
    position: Optional[str] = None
    goals: int = 0
    assists: int = 0
    penalties: int = 0
    played_matches: int = 0


class XGMatch(BaseModel):
    match_id: str
    season: str
    match_date: Optional[date] = None
    home_team: str
    away_team: str
    home_goals: int = 0
    away_goals: int = 0
    home_xg: float = 0.0
    away_xg: float = 0.0
    home_xg_diff: float = Field(default=0.0, description="goals - xg for home team")
    away_xg_diff: float = Field(default=0.0, description="goals - xg for away team")


class XGPlayer(BaseModel):
    season: str
    player_id: str
    player_name: str
    team_name: str
    position: Optional[str] = None
    games: int = 0
    time: int = 0
    goals: int = 0
    assists: int = 0
    shots: int = 0
    key_passes: int = 0
    yellow_cards: int = 0
    red_cards: int = 0
    xg: float = 0.0
    xa: float = 0.0
    xg_chain: float = 0.0
    xg_buildup: float = 0.0
    npg: int = 0
    npxg: float = 0.0
