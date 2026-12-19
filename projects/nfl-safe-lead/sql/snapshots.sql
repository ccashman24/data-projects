-- One row per game and minute of regulation: the margin and who had the ball.
-- Each snapshot is the first scrimmage play at or after that point on the clock,
-- using the score before the snap. Waiting for a scrimmage play means a touchdown's
-- extra point is already counted.
with plays as (
    select
        game_id, season, season_type, play_id, order_sequence, qtr,
        game_seconds_remaining as secs,
        case when posteam = home_team then score_differential else -score_differential end as home_margin,
        posteam = home_team as home_has_ball,
        yardline_100, down, ydstogo,
        case when posteam = home_team then posteam_timeouts_remaining else defteam_timeouts_remaining end as home_timeouts,
        case when posteam = home_team then defteam_timeouts_remaining else posteam_timeouts_remaining end as away_timeouts,
        result as final_home_margin
    from read_parquet('data/raw/play_by_play_*.parquet', union_by_name = true)
    where down is not null
      and qtr <= 4
      and posteam is not null
      and score_differential is not null
      and game_seconds_remaining is not null
),
marks as (
    select unnest(range(1, 60)) as minutes_left
)
select
    p.game_id,
    any_value(p.season) as season,
    any_value(p.season_type) as season_type,
    m.minutes_left,
    arg_max(p.secs, (p.secs, -p.order_sequence)) as actual_secs,
    cast(arg_max(p.home_margin, (p.secs, -p.order_sequence)) as int) as home_margin,
    arg_max(p.home_has_ball, (p.secs, -p.order_sequence)) as home_has_ball,
    arg_max(p.yardline_100, (p.secs, -p.order_sequence)) as yardline_100,
    arg_max(p.down, (p.secs, -p.order_sequence)) as down,
    arg_max(p.ydstogo, (p.secs, -p.order_sequence)) as ydstogo,
    arg_max(p.home_timeouts, (p.secs, -p.order_sequence)) as home_timeouts,
    arg_max(p.away_timeouts, (p.secs, -p.order_sequence)) as away_timeouts,
    any_value(p.final_home_margin) as final_home_margin
from marks m
join plays p on p.secs <= m.minutes_left * 60
group by p.game_id, m.minutes_left
-- Drop the few marks where the next scrimmage play came a minute or more later.
having m.minutes_left * 60 - max(p.secs) < 60
order by p.game_id, m.minutes_left desc
