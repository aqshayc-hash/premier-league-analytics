with source as (
    select * from {{ source('raw', 'raw_xg_players') }}
)

select
    season::text                            as season,
    player_id::text                         as player_id,
    trim(player_name)::text                 as player_name,
    trim(team_name)::text                   as team_name,
    position::text                          as position,
    coalesce(games, 0)::int                 as games,
    coalesce(time, 0)::int                  as time,
    coalesce(goals, 0)::int                 as goals,
    coalesce(assists, 0)::int               as assists,
    coalesce(shots, 0)::int                 as shots,
    coalesce(key_passes, 0)::int            as key_passes,
    coalesce(yellow_cards, 0)::int          as yellow_cards,
    coalesce(red_cards, 0)::int             as red_cards,
    coalesce(xg, 0.0)::numeric(8,3)         as xg,
    coalesce(xa, 0.0)::numeric(8,3)         as xa,
    coalesce(xg_chain, 0.0)::numeric(8,3)   as xg_chain,
    coalesce(xg_buildup, 0.0)::numeric(8,3) as xg_buildup,
    coalesce(npg, 0)::int                   as npg,
    coalesce(npxg, 0.0)::numeric(8,3)       as npxg
from source
