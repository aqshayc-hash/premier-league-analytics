"""dagster-dbt integration — wraps all dbt models as Dagster assets."""

from __future__ import annotations

from pathlib import Path

from dagster_dbt import DbtCliResource, dbt_assets

DBT_PROJECT_DIR = Path(__file__).parent.parent.parent.parent / "dbt"

dbt_resource = DbtCliResource(project_dir=str(DBT_PROJECT_DIR))


@dbt_assets(manifest=DBT_PROJECT_DIR / "target" / "manifest.json")
def pl_dbt_assets(context, dbt: DbtCliResource):
    yield from dbt.cli(["build"], context=context).stream()
