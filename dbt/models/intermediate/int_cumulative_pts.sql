-- Running cumulative points per team per gameweek, per season

with matches as (
    select * from {{ ref('stg_matches') }}
),

-- Expand to one row per team per match
team_gameweek as (
    select
        season,
        gameweek,
        match_date,
        home_team as team,
        case when home_win then 3 when draw then 1 else 0 end as pts,
        home_score                                             as goals_for,
        away_score                                             as goals_against
    from matches
    where gameweek is not null

    union all

    select
        season,
        gameweek,
        match_date,
        away_team as team,
        case when away_win then 3 when draw then 1 else 0 end as pts,
        away_score                                             as goals_for,
        home_score                                             as goals_against
    from matches
    where gameweek is not null
),

cumulative as (
    select
        season,
        gameweek,
        match_date,
        team,
        pts,
        goals_for,
        goals_against,
        sum(pts) over (
            partition by season, team
            order by gameweek, match_date
            rows between unbounded preceding and current row
        ) as cumulative_pts,
        sum(goals_for) over (
            partition by season, team
            order by gameweek, match_date
            rows between unbounded preceding and current row
        ) as cumulative_gf,
        sum(goals_against) over (
            partition by season, team
            order by gameweek, match_date
            rows between unbounded preceding and current row
        ) as cumulative_ga
    from team_gameweek
)

select * from cumulative
