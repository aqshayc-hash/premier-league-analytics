-- Player rankings: goals, assists, xG, per-90 metrics

with player_stats as (
    select * from {{ ref('int_player_stats') }}
)

select
    player_key,
    player_name,
    team_name,
    coalesce(goals, 0)        as goals,
    coalesce(assists, 0)      as assists,
    coalesce(penalties, 0)    as penalties,
    coalesce(matches, 0)      as matches,
    coalesce(minutes, 0)      as minutes,
    coalesce(shots, 0)        as shots,
    round(coalesce(xg, 0)::numeric, 2)    as xg,
    round(coalesce(xa, 0)::numeric, 2)    as xa,
    round(coalesce(npxg, 0)::numeric, 2)  as npxg,
    goals_per_90,
    xg_per_90,
    xg_overperformance,
    -- Ranking columns (usable for ordering in dashboard)
    rank() over (order by coalesce(goals, 0) desc nulls last)   as goals_rank,
    rank() over (order by coalesce(assists, 0) desc nulls last) as assists_rank,
    rank() over (order by coalesce(xg, 0) desc nulls last)      as xg_rank
from player_stats
where goals > 0 or xg > 0
order by goals desc nulls last, xg desc nulls last
