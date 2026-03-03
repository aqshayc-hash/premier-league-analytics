-- Form guide: current form string, PPG, win streak per team (latest season)

with form as (
    select * from {{ ref('int_team_form') }}
),

standings as (
    select * from {{ ref('stg_standings') }}
),

-- Latest season available for each team
latest_form as (
    select
        f.*,
        row_number() over (partition by team order by season desc) as rn
    from form f
),

latest_standings as (
    select
        s.*,
        row_number() over (partition by team_name order by season desc) as rn
    from standings s
),

-- Compute current streak from form string (rightmost contiguous same chars)
form_with_streak as (
    select
        lf.season,
        lf.team,
        lf.form_string,
        lf.pts_last5,
        lf.matches_in_form,
        -- PPG over last 5
        round(lf.pts_last5::numeric / nullif(lf.matches_in_form, 0), 2) as ppg_last5,
        -- Streak: count of trailing identical chars
        (
            length(lf.form_string) -
            length(
                rtrim(
                    lf.form_string,
                    right(lf.form_string, 1)
                )
            )
        ) as streak_length,
        right(lf.form_string, 1) as streak_type  -- W / D / L
    from latest_form lf
    where lf.rn = 1
),

final as (
    select
        fws.season,
        fws.team,
        ls.position,
        ls.points                   as total_points,
        ls.played,
        fws.form_string,
        fws.pts_last5,
        fws.ppg_last5,
        fws.streak_length,
        fws.streak_type,
        fws.streak_length || fws.streak_type as streak_label
    from form_with_streak fws
    left join latest_standings ls
        on lower(trim(fws.team)) = lower(trim(ls.team_name))
        and ls.rn = 1
)

select * from final
order by position nulls last
