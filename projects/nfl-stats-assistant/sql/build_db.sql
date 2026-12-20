-- Turns nflverse play-by-play into tidy tables. Betting lines are left out.
create temp view pbp as
select * from read_parquet('../nfl-safe-lead/data/raw/play_by_play_*.parquet', union_by_name = true);

create or replace table games as
select
    game_id,
    any_value(season)::int as season,
    any_value(season_type) as season_type,
    any_value(week)::int as week,
    any_value(game_date)::date as game_date,
    any_value(home_team) as home_team,
    any_value(away_team) as away_team,
    any_value(home_score)::int as home_score,
    any_value(away_score)::int as away_score,
    case when any_value(result) > 0 then any_value(home_team)
         when any_value(result) < 0 then any_value(away_team) end as winner,
    max(qtr) > 4 as went_to_overtime,
    any_value(stadium) as stadium,
    any_value(roof) as roof,
    any_value(home_coach) as home_coach,
    any_value(away_coach) as away_coach
from pbp
group by game_id;

create or replace table team_games as
select game_id, season, season_type, week, home_team as team, away_team as opponent, true as is_home,
       home_score as points_for, away_score as points_against,
       case when home_score > away_score then 'W' when home_score < away_score then 'L' else 'T' end as result
from games
union all
select game_id, season, season_type, week, away_team, home_team, false,
       away_score, home_score,
       case when away_score > home_score then 'W' when away_score < home_score then 'L' else 'T' end
from games;

create or replace table plays as
select
    game_id, play_id::int as play_id, order_sequence, season::int as season, season_type, week::int as week,
    qtr::int as qtr, game_seconds_remaining::int as game_seconds_remaining,
    posteam, defteam, down::int as down, ydstogo::int as ydstogo, yardline_100::int as yardline_100,
    play_type, "desc" as description, yards_gained::int as yards_gained,
    total_home_score::int as home_score_after, total_away_score::int as away_score_after,
    (complete_pass = 1) as complete_pass, (incomplete_pass = 1) as incomplete_pass,
    (interception = 1) as interception, (sack = 1) as sack, (fumble_lost = 1) as fumble_lost,
    (pass_touchdown = 1) as pass_touchdown, (rush_touchdown = 1) as rush_touchdown,
    (first_down = 1) as first_down, (penalty = 1) as penalty, (two_point_attempt = 1) as two_point_attempt,
    passer_player_id, passer_player_name, passing_yards::int as passing_yards,
    rusher_player_id, rusher_player_name, rushing_yards::int as rushing_yards,
    receiver_player_id, receiver_player_name, receiving_yards::int as receiving_yards,
    kicker_player_id, kicker_player_name, field_goal_result, kick_distance::int as kick_distance,
    epa
from pbp;

-- One row per player who passed, ran, was targeted or kicked. Names in plays are short and
-- their spelling varies, so this gives each ID one full name and enough detail to tell namesakes apart.
create or replace table players as
with appearances as (
    select passer_player_id as player_id, season, posteam from plays
    union all select rusher_player_id, season, posteam from plays
    union all select receiver_player_id, season, posteam from plays
    union all select kicker_player_id, season, posteam from plays
)
select
    a.player_id,
    any_value(p.display_name) as full_name,
    any_value(p.position) as position,
    min(a.season) as first_season,
    max(a.season) as last_season,
    string_agg(distinct a.posteam, ', ' order by a.posteam) as teams
from appearances a
left join read_parquet('data/raw/players.parquet') p on p.gsis_id = a.player_id
where a.player_id is not null
group by a.player_id;
