with source as (
    select * from {{ source('raw', 'raw_xg_matches') }}
)

select
    match_id::text                          as xg_match_id,
    season::text                            as season,
    match_date::date                        as match_date,
    trim(home_team)::text                   as home_team,
    trim(away_team)::text                   as away_team,
    coalesce(home_goals, 0)::int            as home_goals,
    coalesce(away_goals, 0)::int            as away_goals,
    coalesce(home_xg, 0.0)::numeric(6,3)   as home_xg,
    coalesce(away_xg, 0.0)::numeric(6,3)   as away_xg,
    -- xg_diff = actual goals - expected goals (positive = overperformed)
    coalesce(home_xg_diff, 0.0)::numeric(6,3) as home_xg_diff,
    coalesce(away_xg_diff, 0.0)::numeric(6,3) as away_xg_diff,
    -- total match xG
    (coalesce(home_xg, 0.0) + coalesce(away_xg, 0.0))::numeric(6,3) as total_xg
from source
