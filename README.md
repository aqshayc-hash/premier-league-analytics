![CI](https://github.com/aqshayc-hash/premier-league-analytics/actions/workflows/ci.yml/badge.svg)

# Premier League Intelligence

A data engineering + analytics portfolio project powered by the modern DE stack:

**Dagster** (orchestration) · **dbt** (transformation) · **PostgreSQL** (storage) · **Streamlit** (dashboard)

```
docker compose up --build
# → http://localhost:3000   Dagster UI
# → http://localhost:8501   Dashboard
```

---

## Architecture

```
football-data.org ──┐
understat           ├──► Dagster ingestion assets ──► PostgreSQL (raw_*)
football-data.co.uk ┘                                       │
                                                            ▼
                                                    dbt models (staging → intermediate → marts)
                                                            │
                                                            ▼
                                                    Streamlit dashboard (5 tabs)
```

### Data Sources

| Source | Data | API Key? |
|--------|------|----------|
| [football-data.org](https://www.football-data.org/) | Match results, standings, scorers | Yes (free) |
| [understat](https://understat.com/) via `understat` Python lib | xG per match & player | No |
| [football-data.co.uk](https://www.football-data.co.uk/) | Shots, corners, cards, odds | No |

### Seasons covered

`2022/23` · `2023/24` · `2024/25` (static Dagster partitions: `"2022"`, `"2023"`, `"2024"`)

---

## Quick Start

### 1. Prerequisites

- Docker + Docker Compose
- A free API key from [football-data.org](https://www.football-data.org/client/register)

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — set FOOTBALL_DATA_API_KEY
```

### 3. Start everything

```bash
docker compose up --build
```

### 4. Run the pipeline

Open [http://localhost:3000](http://localhost:3000), navigate to **Jobs → full_pipeline_job**, click **Materialize all**, and select partition `2024`.

### 5. View the dashboard

Open [http://localhost:8501](http://localhost:8501).

---

## Project Structure

```
premier-league-analytics/
├── src/pl_analytics/
│   ├── config.py               # Pydantic Settings
│   ├── models.py               # Pydantic data models
│   ├── partitions.py           # Season partitions (2022/23/24)
│   ├── dagster_definitions.py  # Jobs, schedules, resources
│   ├── clients/
│   │   ├── football_data_client.py
│   │   ├── understat_client.py
│   │   └── fdco_client.py
│   └── assets/
│       ├── ingestion.py        # 6 raw ingestion assets
│       └── dbt_assets.py       # dagster-dbt integration
├── dbt/
│   ├── models/
│   │   ├── staging/            # stg_matches, stg_standings, stg_scorers, stg_xg, stg_xg_players
│   │   ├── intermediate/       # int_team_form, int_cumulative_pts, int_player_stats
│   │   └── marts/              # mart_form_guide, mart_title_race, mart_relegation,
│   │                           #   mart_player_rankings, mart_season_summary
│   └── tests/
├── dashboard/app.py            # Streamlit — 5 tabs
└── tests/                      # pytest with mocked clients
```

---

## Dashboard Tabs

| Tab | Description |
|-----|-------------|
| 📊 League Table | Standings with xG vs actual pts + overperformance colour coding |
| 🔥 Form Guide | Colour-coded W/D/L chips, PPG, current streak |
| 🏆 Title Race | Plotly line chart: cumulative points by GW for top 6 |
| ⬇️ Relegation Battle | Same for bottom 6, with relegation threshold line |
| 👟 Player Stats | Sortable table + Goals vs xG scatter, filter by team/goals |

---

## Development

```bash
# Install dev dependencies
uv pip install -e ".[dev,dashboard]"

# Run tests
uv run pytest tests/ -v

# Lint
uv run ruff check src/ tests/

# dbt compile (requires Postgres running)
uv run dbt compile --project-dir dbt/ --profiles-dir dbt/
```

---

## Schedules

| Job | Schedule |
|-----|----------|
| `ingestion_job` | Every Monday 05:00 UTC |
| `full_pipeline_job` | Every Monday 06:00 UTC |

---

## Data Credits

- Match data © [football-data.org](https://www.football-data.org/) — free tier
- xG data © [understat.com](https://understat.com/)
- Match stats © [football-data.co.uk](https://www.football-data.co.uk/)
