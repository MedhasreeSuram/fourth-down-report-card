SELECT
  game_id,
  posteam,
  result,
  CASE
    WHEN posteam = home_team AND result > 0 THEN 1
    WHEN posteam = away_team AND result < 0 THEN 1
    ELSE 0
  END AS posteam_won
FROM plays
WHERE season = 2022
  AND posteam IS NOT NULL
  AND result != 0
ORDER BY game_id, play_id
LIMIT 20;
