# NFL database

Play-by-play data from nflverse: every game from the 2010 to 2025 seasons, playoffs included. DuckDB SQL.

## games (one row per game)
game_id, season, season_type ('REG' or 'POST'), week, game_date, home_team, away_team, home_score, away_score, winner (null for a tie), went_to_overtime, stadium, roof ('outdoors', 'dome', 'closed', 'open'), home_coach, away_coach

## team_games (two rows per game, one for each team)
game_id, season, season_type, week, team, opponent, is_home, points_for, points_against, result ('W', 'L', 'T')

## players (one row per player who passed, ran, was targeted or kicked)
player_id, full_name, position, first_season, last_season, teams (seasons and teams are those in this database)

Always identify players by ID. The short names in plays, such as 'T.Brady', aren't reliable: one player can appear under several spellings, and different players can share one. To find a player, look up full_name here, then match player_id to passer_player_id, rusher_player_id, receiver_player_id or kicker_player_id. A few full names belong to more than one player, so check position, teams and seasons. To rank players, group by ID and join here for the name.

## plays (one row per play)
- Game: game_id, play_id, order_sequence, season, season_type, week
- Situation before the snap: qtr (5 and up is overtime), game_seconds_remaining, posteam (offense), defteam, down, ydstogo, yardline_100 (yards to the opponent's end zone)
- Overtime clock: game_seconds_remaining restarts in overtime, so a filter such as `<= 120` keeps only the end of overtime. To include all of overtime, use `qtr >= 5` on its own.
- What happened: play_type ('pass', 'run', 'punt', 'field_goal', 'kickoff', 'extra_point', 'qb_kneel', 'qb_spike', 'no_play'), description, yards_gained, home_score_after, away_score_after, epa
- True/false: complete_pass, incomplete_pass, interception, sack, fumble_lost, pass_touchdown, rush_touchdown, first_down, penalty, two_point_attempt
- Passing: passer_player_id, passer_player_name, passing_yards
- Rushing: rusher_player_id, rusher_player_name, rushing_yards
- Receiving: receiver_player_id, receiver_player_name, receiving_yards
- Kicking: kicker_player_id, kicker_player_name, field_goal_result ('made', 'missed', 'blocked'), kick_distance
