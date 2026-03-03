"""Tests for ingestion assets — clients and DB writes are mocked."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pandas as pd
import pytest
from dagster import build_asset_context

from pl_analytics.assets.ingestion import (
    raw_match_stats,
    raw_matches,
    raw_scorers,
    raw_standings,
    raw_xg_matches,
    raw_xg_players,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_context(partition_key: str = "2022"):
    return build_asset_context(partition_key=partition_key)


# ---------------------------------------------------------------------------
# raw_matches
# ---------------------------------------------------------------------------

class TestRawMatchesAsset:
    def test_writes_rows_to_postgres(self, sample_matches_response):
        ctx = _make_context("2022")

        with (
            patch("pl_analytics.assets.ingestion.FootballDataClient") as MockClient,
            patch("pl_analytics.assets.ingestion._upsert_dataframe") as mock_upsert,
            patch("pl_analytics.assets.ingestion._ensure_table_exists"),
        ):
            instance = MockClient.return_value
            instance.get_matches.return_value = sample_matches_response["matches"]
            mock_upsert.return_value = 2

            raw_matches(ctx)

            instance.get_matches.assert_called_once_with("2022")
            mock_upsert.assert_called_once()
            call_args = mock_upsert.call_args
            df: pd.DataFrame = call_args[0][0]
            assert len(df) == 2
            assert "match_id" in df.columns
            assert "season" in df.columns

    def test_sets_correct_season_on_rows(self, sample_matches_response):
        ctx = _make_context("2023")

        with (
            patch("pl_analytics.assets.ingestion.FootballDataClient") as MockClient,
            patch("pl_analytics.assets.ingestion._upsert_dataframe") as mock_upsert,
            patch("pl_analytics.assets.ingestion._ensure_table_exists"),
        ):
            instance = MockClient.return_value
            instance.get_matches.return_value = sample_matches_response["matches"]
            mock_upsert.return_value = 2

            raw_matches(ctx)

            df: pd.DataFrame = mock_upsert.call_args[0][0]
            assert all(df["season"] == "2023")


# ---------------------------------------------------------------------------
# raw_standings
# ---------------------------------------------------------------------------

class TestRawStandingsAsset:
    def test_writes_standings_rows(self, sample_standings_response):
        ctx = _make_context("2022")

        with (
            patch("pl_analytics.assets.ingestion.FootballDataClient") as MockClient,
            patch("pl_analytics.assets.ingestion._upsert_dataframe") as mock_upsert,
            patch("pl_analytics.assets.ingestion._ensure_table_exists"),
        ):
            instance = MockClient.return_value
            # standings returns the table list (already parsed)
            instance.get_standings.return_value = sample_standings_response["standings"][0]["table"]
            mock_upsert.return_value = 1

            raw_standings(ctx)

            df: pd.DataFrame = mock_upsert.call_args[0][0]
            assert len(df) == 1
            assert df.iloc[0]["team_name"] == "Arsenal FC"
            assert df.iloc[0]["points"] == 84


# ---------------------------------------------------------------------------
# raw_scorers
# ---------------------------------------------------------------------------

class TestRawScorersAsset:
    def test_writes_scorer_rows(self, sample_scorers_response):
        ctx = _make_context("2022")

        with (
            patch("pl_analytics.assets.ingestion.FootballDataClient") as MockClient,
            patch("pl_analytics.assets.ingestion._upsert_dataframe") as mock_upsert,
            patch("pl_analytics.assets.ingestion._ensure_table_exists"),
        ):
            instance = MockClient.return_value
            instance.get_scorers.return_value = sample_scorers_response["scorers"]
            mock_upsert.return_value = 1

            raw_scorers(ctx)

            df: pd.DataFrame = mock_upsert.call_args[0][0]
            assert df.iloc[0]["player_name"] == "Erling Haaland"
            assert df.iloc[0]["goals"] == 36


# ---------------------------------------------------------------------------
# raw_xg_matches
# ---------------------------------------------------------------------------

class TestRawXGMatchesAsset:
    def test_writes_xg_rows(self, sample_understat_results):
        ctx = _make_context("2022")

        with (
            patch("pl_analytics.assets.ingestion.UnderstatClient") as MockClient,
            patch("pl_analytics.assets.ingestion._upsert_dataframe") as mock_upsert,
            patch("pl_analytics.assets.ingestion._ensure_table_exists"),
        ):
            instance = MockClient.return_value
            instance.get_league_xg.return_value = sample_understat_results
            mock_upsert.return_value = 1

            raw_xg_matches(ctx)

            df: pd.DataFrame = mock_upsert.call_args[0][0]
            assert len(df) == 1
            assert df.iloc[0]["home_team"] == "Arsenal"
            assert df.iloc[0]["home_xg"] == pytest.approx(1.85, abs=0.01)
            assert df.iloc[0]["home_xg_diff"] == pytest.approx(0.15, abs=0.01)


# ---------------------------------------------------------------------------
# raw_xg_players
# ---------------------------------------------------------------------------

class TestRawXGPlayersAsset:
    def test_writes_player_rows(self, sample_understat_players):
        ctx = _make_context("2022")

        with (
            patch("pl_analytics.assets.ingestion.UnderstatClient") as MockClient,
            patch("pl_analytics.assets.ingestion._upsert_dataframe") as mock_upsert,
            patch("pl_analytics.assets.ingestion._ensure_table_exists"),
        ):
            instance = MockClient.return_value
            instance.get_league_players.return_value = sample_understat_players
            mock_upsert.return_value = 1

            raw_xg_players(ctx)

            df: pd.DataFrame = mock_upsert.call_args[0][0]
            assert df.iloc[0]["player_name"] == "Erling Haaland"
            assert df.iloc[0]["xg"] == pytest.approx(28.43, abs=0.01)
            assert df.iloc[0]["goals"] == 36


# ---------------------------------------------------------------------------
# raw_match_stats
# ---------------------------------------------------------------------------

class TestRawMatchStatsAsset:
    def test_writes_fdco_rows(self):
        ctx = _make_context("2022")
        mock_rows = [
            {"Div": "E0", "HomeTeam": "Arsenal", "AwayTeam": "Crystal Palace", "FTHG": 2, "FTAG": 0, "season": "2022"},
        ]

        with (
            patch("pl_analytics.assets.ingestion.FDCOClient") as MockClient,
            patch("pl_analytics.assets.ingestion._upsert_dataframe") as mock_upsert,
            patch("pl_analytics.assets.ingestion._ensure_table_exists"),
        ):
            instance = MockClient.return_value
            instance.get_match_stats.return_value = mock_rows
            mock_upsert.return_value = 1

            raw_match_stats(ctx)

            df: pd.DataFrame = mock_upsert.call_args[0][0]
            assert len(df) == 1
