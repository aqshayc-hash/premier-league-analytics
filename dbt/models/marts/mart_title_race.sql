-- Cumulative points by gameweek for the top-6 teams in the latest season

with cum as (
    select * from {{ ref('int_cumulative_pts') }}
),

-- Identify the top-6 teams in the most recent season by final gameweek points
latest_season as (
    select max(season) as season from cum
),

final_standings as (
    select
        c.season,
        c.team,
        max(c.cumulative_pts) as final_pts
    from cum c
    inner join latest_season ls on c.season = ls.season
    group by c.season, c.team
),

top6 as (
    select team
    from final_standings
    order by final_pts desc
    limit 6
),

filtered as (
    select
        c.season,
        c.gameweek,
        c.match_date,
        c.team,
        c.cumulative_pts
    from cum c
    inner join latest_season ls on c.season = ls.season
    inner join top6 on c.team = top6.team
)

select * from filtered
order by gameweek, team
