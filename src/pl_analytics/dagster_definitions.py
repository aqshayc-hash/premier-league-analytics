"""Top-level Dagster Definitions — assets, jobs, schedules, resources."""

from __future__ import annotations

from pathlib import Path

from dagster import (
    AssetSelection,
    Definitions,
    ScheduleDefinition,
    define_asset_job,
)
from dagster_dbt import DbtCliResource

from pl_analytics.assets.dbt_assets import pl_dbt_assets
from pl_analytics.assets.ingestion import (
    raw_match_stats,
    raw_matches,
    raw_scorers,
    raw_standings,
    raw_xg_matches,
    raw_xg_players,
)
from pl_analytics.config import settings

DBT_PROJECT_DIR = Path(__file__).parent.parent.parent / "dbt"

# ---------------------------------------------------------------------------
# Asset selection helpers
# ---------------------------------------------------------------------------

ingestion_selection = AssetSelection.groups("ingestion")
transform_selection = AssetSelection.groups("transform")
all_selection = AssetSelection.all()

# ---------------------------------------------------------------------------
# Jobs
# ---------------------------------------------------------------------------

ingestion_job = define_asset_job(
    name="ingestion_job",
    selection=ingestion_selection,
    description="Pulls raw data from all three sources into PostgreSQL.",
)

transform_job = define_asset_job(
    name="transform_job",
    selection=ingestion_selection | transform_selection,
    description="Ingestion + dbt transformation pipeline.",
)

full_pipeline_job = define_asset_job(
    name="full_pipeline_job",
    selection=all_selection,
    description="End-to-end: ingest → transform → ready for dashboard.",
)

# ---------------------------------------------------------------------------
# Schedules
# ---------------------------------------------------------------------------

ingestion_schedule = ScheduleDefinition(
    name="ingestion_schedule",
    cron_schedule="0 5 * * 1",  # Monday 05:00 UTC
    job=ingestion_job,
)

full_pipeline_schedule = ScheduleDefinition(
    name="full_pipeline_schedule",
    cron_schedule="0 6 * * 1",  # Monday 06:00 UTC
    job=full_pipeline_job,
)

# ---------------------------------------------------------------------------
# Definitions
# ---------------------------------------------------------------------------

defs = Definitions(
    assets=[
        raw_matches,
        raw_standings,
        raw_scorers,
        raw_xg_matches,
        raw_xg_players,
        raw_match_stats,
        pl_dbt_assets,
    ],
    jobs=[ingestion_job, transform_job, full_pipeline_job],
    schedules=[ingestion_schedule, full_pipeline_schedule],
    resources={
        "dbt": DbtCliResource(project_dir=str(DBT_PROJECT_DIR)),
    },
)
