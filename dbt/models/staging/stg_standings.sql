with source as (
    select * from {{ source('raw', 'raw_standings') }}
)

select
    season::text                    as season,
    position::int                   as position,
    team_id::bigint                 as team_id,
    trim(team_name)::text           as team_name,
    played::int                     as played,
    won::int                        as won,
    drawn::int                      as drawn,
    lost::int                       as lost,
    goals_for::int                  as goals_for,
    goals_against::int              as goals_against,
    goal_difference::int            as goal_difference,
    points::int                     as points,
    form::text                      as form
from source
