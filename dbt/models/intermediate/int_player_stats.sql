-- Aggregated player stats across all seasons: goals, assists, xG, per-90 metrics

with scorers as (
    select * from {{ ref('stg_scorers') }}
),

xg_players as (
    select * from {{ ref('stg_xg_players') }}
),

-- Aggregate scorers across seasons
scorer_totals as (
    select
        player_id,
        player_name,
        -- Use the most recent team name
        (array_agg(team_name order by season desc))[1] as team_name,
        sum(goals)          as total_goals,
        sum(assists)        as total_assists,
        sum(penalties)      as total_penalties,
        sum(played_matches) as total_matches
    from scorers
    group by player_id, player_name
),

-- Aggregate xG players across seasons
xg_totals as (
    select
        player_name,
        (array_agg(team_name order by season desc))[1] as xg_team_name,
        sum(goals)          as xg_goals,
        sum(assists)        as xg_assists,
        sum(xg)             as total_xg,
        sum(xa)             as total_xa,
        sum(npxg)           as total_npxg,
        sum(time)           as total_minutes,
        sum(games)          as total_games,
        sum(shots)          as total_shots
    from xg_players
    group by player_name
),

joined as (
    select
        coalesce(s.player_id::text, x.player_name) as player_key,
        coalesce(s.player_name, x.player_name)      as player_name,
        coalesce(s.team_name, x.xg_team_name)       as team_name,
        coalesce(s.total_goals, x.xg_goals)         as goals,
        coalesce(s.total_assists, x.xg_assists)      as assists,
        s.total_penalties                            as penalties,
        coalesce(s.total_matches, x.total_games)     as matches,
        x.total_xg                                   as xg,
        x.total_xa                                   as xa,
        x.total_npxg                                 as npxg,
        x.total_minutes                              as minutes,
        x.total_shots                                as shots,
        -- Per-90 metrics (guard against division by zero)
        case when x.total_minutes > 0
            then round((coalesce(s.total_goals, x.xg_goals)::numeric / x.total_minutes) * 90, 2)
        end as goals_per_90,
        case when x.total_minutes > 0
            then round((x.total_xg::numeric / x.total_minutes) * 90, 2)
        end as xg_per_90,
        -- Over/under performance
        case when x.total_xg is not null
            then round(coalesce(s.total_goals, x.xg_goals)::numeric - x.total_xg::numeric, 2)
        end as xg_overperformance
    from scorer_totals s
    full outer join xg_totals x
        on lower(trim(s.player_name)) = lower(trim(x.player_name))
)

select * from joined
