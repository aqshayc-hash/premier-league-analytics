"""football-data.co.uk CSV downloader for detailed Premier League match stats."""

from __future__ import annotations

import io
import logging
from typing import Any

import pandas as pd
import requests

logger = logging.getLogger(__name__)

# football-data.co.uk uses a two-letter code in the URL path
# e.g. https://www.football-data.co.uk/mmz4281/2324/E0.csv
BASE_URL = "https://www.football-data.co.uk/mmz4281"

# Map season start-year → URL slug (e.g. 2022 → "2223")
SEASON_SLUGS: dict[str, str] = {
    "2022": "2223",
    "2023": "2324",
    "2024": "2425",
}

DEFAULT_TIMEOUT = 30


class FDCOClient:
    """Downloads EPL match stats CSVs from football-data.co.uk."""

    def get_match_stats(self, season: str) -> list[dict[str, Any]]:
        """Download and parse EPL match stats for the given season start year.

        Returns a list of row dicts (one per match).
        """
        slug = SEASON_SLUGS.get(season)
        if not slug:
            raise ValueError(f"Unknown season: {season}. Known seasons: {list(SEASON_SLUGS)}")

        url = f"{BASE_URL}/{slug}/E0.csv"
        logger.info("Fetching FDCO CSV from %s", url)

        response = requests.get(url, timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()

        # Some CSVs have trailing commas / blank columns — drop them
        df = pd.read_csv(io.StringIO(response.text), on_bad_lines="skip")
        df = df.dropna(how="all", axis=1)
        df["season"] = season

        return df.to_dict(orient="records")
