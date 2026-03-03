with source as (
    select * from {{ source('raw', 'raw_matches') }}
),

cleaned as (
    select
        match_id::bigint                          as match_id,
        season::text                              as season,
        gameweek::int                             as gameweek,
        match_date::date                          as match_date,
        status::text                              as status,
        home_team::text                           as home_team,
        away_team::text                           as away_team,
        home_score::int                           as home_score,
        away_score::int                           as away_score,
        competition::text                         as competition,

        -- Derived columns
        case
            when home_score is not null and away_score is not null
            then home_score + away_score
        end                                       as total_goals,

        case
            when home_score > away_score  then 'H'
            when home_score < away_score  then 'A'
            when home_score = away_score  then 'D'
        end                                       as result,

        case
            when home_score is not null and away_score is not null
            then home_score::text || '-' || away_score::text
        end                                       as result_label,

        home_score > away_score                   as home_win,
        home_score = away_score                   as draw,
        home_score < away_score                   as away_win
    from source
    where status = 'FINISHED'
)

select * from cleaned
