"""Dagster ingestion assets — pull raw data from all three sources into PostgreSQL."""

from __future__ import annotations

import json
import logging
from typing import Any

import pandas as pd
import sqlalchemy as sa
from dagster import AssetExecutionContext, asset

from pl_analytics.clients import FDCOClient, FootballDataClient, UnderstatClient
from pl_analytics.config import settings
from pl_analytics.partitions import season_partitions

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _engine() -> sa.Engine:
    return sa.create_engine(settings.postgres_url)


def _upsert_dataframe(df: pd.DataFrame, table_name: str, season: str) -> int:
    """Write *df* to *table_name*, replacing rows for this season.

    Strategy: DELETE WHERE season = X, then bulk INSERT.
    Keeps re-runs idempotent without needing a MERGE statement.
    """
    engine = _engine()
    with engine.begin() as conn:
        conn.execute(
            sa.text(f"DELETE FROM {table_name} WHERE season = :season"),
            {"season": season},
        )
        df.to_sql(table_name, con=conn, if_exists="append", index=False, method="multi")
    return len(df)


def _ensure_table_exists(df: pd.DataFrame, table_name: str) -> None:
    """Create table if it does not exist yet, inferring schema from the DataFrame."""
    engine = _engine()
    with engine.begin() as conn:
        df.head(0).to_sql(table_name, con=conn, if_exists="append", index=False)


def _normalise_json_col(data: list[dict[str, Any]], json_col: str) -> list[dict[str, Any]]:
    """Serialise any nested dict/list column to JSON string so it survives to_sql."""
    for row in data:
        val = row.get(json_col)
        if isinstance(val, (dict, list)):
            row[json_col] = json.dumps(val)
    return data


# ---------------------------------------------------------------------------
# Assets
# ---------------------------------------------------------------------------

@asset(
    group_name="ingestion",
    partitions_def=season_partitions,
    description="Raw match results from football-data.org — one row per match.",
)
def raw_matches(context: AssetExecutionContext) -> None:
    season = context.partition_key
    client = FootballDataClient(api_key=settings.football_data_api_key)
    matches = client.get_matches(season)
    context.log.info("Fetched %d matches for season %s", len(matches), season)

    rows = []
    for m in matches:
        score = m.get("score", {})
        ft = score.get("fullTime", {})
        rows.append(
            {
                "season": season,
                "match_id": m["id"],
                "gameweek": m.get("matchday"),
                "match_date": m.get("utcDate", "")[:10] or None,
                "status": m.get("status", ""),
                "home_team": m["homeTeam"]["name"],
                "away_team": m["awayTeam"]["name"],
                "home_score": ft.get("home"),
                "away_score": ft.get("away"),
                "competition": "PL",
            }
        )

    df = pd.DataFrame(rows)
    _ensure_table_exists(df, "raw_matches")
    written = _upsert_dataframe(df, "raw_matches", season)
    context.add_output_metadata({"rows_written": written, "season": season})


@asset(
    group_name="ingestion",
    partitions_def=season_partitions,
    description="Current standings table from football-data.org.",
)
def raw_standings(context: AssetExecutionContext) -> None:
    season = context.partition_key
    client = FootballDataClient(api_key=settings.football_data_api_key)
    table = client.get_standings(season)
    context.log.info("Fetched %d standings rows for season %s", len(table), season)

    rows = []
    for entry in table:
        team = entry.get("team", {})
        rows.append(
            {
                "season": season,
                "position": entry.get("position"),
                "team_id": team.get("id"),
                "team_name": team.get("name"),
                "played": entry.get("playedGames"),
                "won": entry.get("won"),
                "drawn": entry.get("draw"),
                "lost": entry.get("lost"),
                "goals_for": entry.get("goalsFor"),
                "goals_against": entry.get("goalsAgainst"),
                "goal_difference": entry.get("goalDifference"),
                "points": entry.get("points"),
                "form": entry.get("form"),
            }
        )

    df = pd.DataFrame(rows)
    _ensure_table_exists(df, "raw_standings")
    written = _upsert_dataframe(df, "raw_standings", season)
    context.add_output_metadata({"rows_written": written, "season": season})


@asset(
    group_name="ingestion",
    partitions_def=season_partitions,
    description="Top-50 scorers per season from football-data.org.",
)
def raw_scorers(context: AssetExecutionContext) -> None:
    season = context.partition_key
    client = FootballDataClient(api_key=settings.football_data_api_key)
    scorers = client.get_scorers(season, limit=50)
    context.log.info("Fetched %d scorers for season %s", len(scorers), season)

    rows = []
    for entry in scorers:
        player = entry.get("player", {})
        team = entry.get("team", {})
        rows.append(
            {
                "season": season,
                "player_id": player.get("id"),
                "player_name": player.get("name"),
                "team_name": team.get("name"),
                "nationality": player.get("nationality"),
                "position": player.get("position"),
                "goals": entry.get("goals", 0),
                "assists": entry.get("assists", 0),
                "penalties": entry.get("penalties", 0),
                "played_matches": entry.get("playedMatches", 0),
            }
        )

    df = pd.DataFrame(rows)
    _ensure_table_exists(df, "raw_scorers")
    written = _upsert_dataframe(df, "raw_scorers", season)
    context.add_output_metadata({"rows_written": written, "season": season})


@asset(
    group_name="ingestion",
    partitions_def=season_partitions,
    description="Match-level xG data from understat.",
)
def raw_xg_matches(context: AssetExecutionContext) -> None:
    season = context.partition_key
    client = UnderstatClient()
    results = client.get_league_xg(season)
    context.log.info("Fetched %d xG match rows for season %s", len(results), season)

    rows = []
    for r in results:
        home_goals = int(r.get("goals", {}).get("h", 0) or 0)
        away_goals = int(r.get("goals", {}).get("a", 0) or 0)
        home_xg = float(r.get("xG", {}).get("h", 0.0) or 0.0)
        away_xg = float(r.get("xG", {}).get("a", 0.0) or 0.0)
        rows.append(
            {
                "season": season,
                "match_id": str(r.get("id", "")),
                "match_date": r.get("datetime", "")[:10] or None,
                "home_team": r.get("h", {}).get("title", ""),
                "away_team": r.get("a", {}).get("title", ""),
                "home_goals": home_goals,
                "away_goals": away_goals,
                "home_xg": home_xg,
                "away_xg": away_xg,
                "home_xg_diff": round(home_goals - home_xg, 3),
                "away_xg_diff": round(away_goals - away_xg, 3),
            }
        )

    df = pd.DataFrame(rows)
    _ensure_table_exists(df, "raw_xg_matches")
    written = _upsert_dataframe(df, "raw_xg_matches", season)
    context.add_output_metadata({"rows_written": written, "season": season})


@asset(
    group_name="ingestion",
    partitions_def=season_partitions,
    description="Player-level xG stats from understat.",
)
def raw_xg_players(context: AssetExecutionContext) -> None:
    season = context.partition_key
    client = UnderstatClient()
    players = client.get_league_players(season)
    context.log.info("Fetched %d xG player rows for season %s", len(players), season)

    rows = []
    for p in players:
        rows.append(
            {
                "season": season,
                "player_id": str(p.get("id", "")),
                "player_name": p.get("player_name", ""),
                "team_name": p.get("team_title", ""),
                "position": p.get("position", ""),
                "games": int(p.get("games", 0) or 0),
                "time": int(p.get("time", 0) or 0),
                "goals": int(p.get("goals", 0) or 0),
                "assists": int(p.get("assists", 0) or 0),
                "shots": int(p.get("shots", 0) or 0),
                "key_passes": int(p.get("key_passes", 0) or 0),
                "yellow_cards": int(p.get("yellow_cards", 0) or 0),
                "red_cards": int(p.get("red_cards", 0) or 0),
                "xg": float(p.get("xG", 0.0) or 0.0),
                "xa": float(p.get("xA", 0.0) or 0.0),
                "xg_chain": float(p.get("xGChain", 0.0) or 0.0),
                "xg_buildup": float(p.get("xGBuildup", 0.0) or 0.0),
                "npg": int(p.get("npg", 0) or 0),
                "npxg": float(p.get("npxG", 0.0) or 0.0),
            }
        )

    df = pd.DataFrame(rows)
    _ensure_table_exists(df, "raw_xg_players")
    written = _upsert_dataframe(df, "raw_xg_players", season)
    context.add_output_metadata({"rows_written": written, "season": season})


@asset(
    group_name="ingestion",
    partitions_def=season_partitions,
    description="Detailed match stats (shots, corners, cards, odds) from football-data.co.uk CSV.",
)
def raw_match_stats(context: AssetExecutionContext) -> None:
    season = context.partition_key
    client = FDCOClient()
    rows = client.get_match_stats(season)
    context.log.info("Fetched %d match stat rows for season %s", len(rows), season)

    df = pd.DataFrame(rows)
    # Flatten any remaining object columns to strings
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].astype(str)

    _ensure_table_exists(df, "raw_match_stats")
    written = _upsert_dataframe(df, "raw_match_stats", season)
    context.add_output_metadata({"rows_written": written, "season": season})
