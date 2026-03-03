"""Tests for API clients — all HTTP calls are mocked."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import requests

from pl_analytics.clients.fdco_client import FDCOClient
from pl_analytics.clients.football_data_client import FootballDataClient


# ---------------------------------------------------------------------------
# FootballDataClient
# ---------------------------------------------------------------------------

class TestFootballDataClient:
    def _client(self) -> FootballDataClient:
        return FootballDataClient(api_key="test-key-123")

    def test_get_matches_parses_response(self, sample_matches_response):
        client = self._client()
        mock_resp = MagicMock()
        mock_resp.json.return_value = sample_matches_response
        mock_resp.raise_for_status.return_value = None

        with patch.object(client._session, "get", return_value=mock_resp):
            matches = client.get_matches("2022")

        assert len(matches) == 2
        assert matches[0]["id"] == 1001
        assert matches[0]["homeTeam"]["name"] == "Arsenal FC"

    def test_get_matches_empty(self):
        client = self._client()
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"matches": []}
        mock_resp.raise_for_status.return_value = None

        with patch.object(client._session, "get", return_value=mock_resp):
            matches = client.get_matches("2022")

        assert matches == []

    def test_get_standings_returns_total_table(self, sample_standings_response):
        client = self._client()
        mock_resp = MagicMock()
        mock_resp.json.return_value = sample_standings_response
        mock_resp.raise_for_status.return_value = None

        with patch.object(client._session, "get", return_value=mock_resp):
            table = client.get_standings("2022")

        assert len(table) == 1
        assert table[0]["team"]["name"] == "Arsenal FC"
        assert table[0]["points"] == 84

    def test_get_scorers(self, sample_scorers_response):
        client = self._client()
        mock_resp = MagicMock()
        mock_resp.json.return_value = sample_scorers_response
        mock_resp.raise_for_status.return_value = None

        with patch.object(client._session, "get", return_value=mock_resp):
            scorers = client.get_scorers("2022")

        assert len(scorers) == 1
        assert scorers[0]["player"]["name"] == "Erling Haaland"
        assert scorers[0]["goals"] == 36

    def test_get_matches_raises_on_http_error(self):
        client = self._client()
        mock_resp = MagicMock()
        mock_resp.raise_for_status.side_effect = requests.HTTPError("429 Too Many Requests")

        with patch.object(client._session, "get", return_value=mock_resp):
            with pytest.raises(requests.HTTPError):
                client.get_matches("2022")

    def test_api_key_sent_in_header(self):
        client = FootballDataClient(api_key="secret-key")
        assert client._session.headers["X-Auth-Token"] == "secret-key"


# ---------------------------------------------------------------------------
# FDCOClient
# ---------------------------------------------------------------------------

class TestFDCOClient:
    CSV_CONTENT = (
        "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR\n"
        "E0,06/08/2022,Arsenal,Crystal Palace,2,0,H\n"
        "E0,07/08/2022,Man City,West Ham,2,0,H\n"
    )

    def test_get_match_stats_parses_csv(self):
        client = FDCOClient()
        mock_resp = MagicMock()
        mock_resp.text = self.CSV_CONTENT
        mock_resp.raise_for_status.return_value = None

        with patch("pl_analytics.clients.fdco_client.requests.get", return_value=mock_resp):
            rows = client.get_match_stats("2022")

        assert len(rows) == 2
        assert rows[0]["HomeTeam"] == "Arsenal"
        assert rows[0]["season"] == "2022"

    def test_get_match_stats_unknown_season(self):
        client = FDCOClient()
        with pytest.raises(ValueError, match="Unknown season"):
            client.get_match_stats("2099")

    def test_get_match_stats_http_error(self):
        client = FDCOClient()
        mock_resp = MagicMock()
        mock_resp.raise_for_status.side_effect = requests.HTTPError("404")

        with patch("pl_analytics.clients.fdco_client.requests.get", return_value=mock_resp):
            with pytest.raises(requests.HTTPError):
                client.get_match_stats("2022")
