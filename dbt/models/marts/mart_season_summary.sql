-- Per-team season summary: GF, GA, xG, xGA, points, position, overperformance index

with standings as (
    select * from {{ ref('stg_standings') }}
),

xg_matches as (
    select * from {{ ref('stg_xg') }}
),

-- Aggregate xG for/against per team per season
team_xg as (
    select
        season,
        home_team as team,
        sum(home_xg)   as xg_for,
        sum(away_xg)   as xg_against
    from xg_matches
    group by season, home_team

    union all

    select
        season,
        away_team as team,
        sum(away_xg)   as xg_for,
        sum(home_xg)   as xg_against
    from xg_matches
    group by season, away_team
),

team_xg_agg as (
    select
        season,
        team,
        sum(xg_for)     as xg_for,
        sum(xg_against) as xg_against
    from team_xg
    group by season, team
),

joined as (
    select
        s.season,
        s.position,
        s.team_name,
        s.played,
        s.won,
        s.drawn,
        s.lost,
        s.goals_for,
        s.goals_against,
        s.goal_difference,
        s.points,
        round(x.xg_for::numeric, 1)     as xg_for,
        round(x.xg_against::numeric, 1) as xg_against,
        round((x.xg_for - x.xg_against)::numeric, 1) as xg_difference,
        -- Estimate expected points from xG differential
        -- Simplified: xG pts ≈ (xGF / (xGF + xGA)) * 3 * played
        case
            when x.xg_for + x.xg_against > 0 then
                round(
                    (x.xg_for / (x.xg_for + x.xg_against) * 3 * s.played)::numeric,
                    1
                )
        end as xg_pts_estimate,
        -- Overperformance index = actual pts - xG pts estimate
        case
            when x.xg_for + x.xg_against > 0 then
                round(
                    (s.points - (x.xg_for / (x.xg_for + x.xg_against) * 3 * s.played))::numeric,
                    1
                )
        end as overperformance_index
    from standings s
    left join team_xg_agg x
        on lower(trim(s.team_name)) = lower(trim(x.team))
        and s.season = x.season
)

select * from joined
order by season desc, position asc
