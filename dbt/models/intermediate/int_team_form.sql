-- Last-5 form per team per season, ordered by match date

with matches as (
    select * from {{ ref('stg_matches') }}
),

-- Expand each match into two "team perspective" rows
team_matches as (
    select
        season,
        match_date,
        home_team                     as team,
        result                        as raw_result,
        case result when 'H' then 'W' when 'D' then 'D' when 'A' then 'L' end as form_char,
        case result when 'H' then 3   when 'D' then 1   when 'A' then 0   end as pts
    from matches

    union all

    select
        season,
        match_date,
        away_team                     as team,
        result                        as raw_result,
        case result when 'A' then 'W' when 'D' then 'D' when 'H' then 'L' end as form_char,
        case result when 'A' then 3   when 'D' then 1   when 'H' then 0   end as pts
    from matches
),

ranked as (
    select
        *,
        row_number() over (
            partition by season, team
            order by match_date desc
        ) as recency_rank
    from team_matches
),

-- Keep only last 5 matches
last5 as (
    select * from ranked where recency_rank <= 5
),

-- Aggregate into form string
form_agg as (
    select
        season,
        team,
        -- Concatenate in chronological order (oldest → newest = left → right)
        string_agg(form_char, '' order by match_date asc)  as form_string,
        sum(pts)                                            as pts_last5,
        count(*)                                            as matches_in_form
    from last5
    group by season, team
)

select * from form_agg
