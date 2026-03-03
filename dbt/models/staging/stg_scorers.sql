with source as (
    select * from {{ source('raw', 'raw_scorers') }}
)

select
    season::text                    as season,
    player_id::bigint               as player_id,
    trim(player_name)::text         as player_name,
    trim(team_name)::text           as team_name,
    nationality::text               as nationality,
    position::text                  as position,
    coalesce(goals, 0)::int         as goals,
    coalesce(assists, 0)::int       as assists,
    coalesce(penalties, 0)::int     as penalties,
    coalesce(played_matches, 0)::int as played_matches
from source
