-- Where does the other team usually start after a punt?
WITH ordered AS (
    SELECT season, play_type, yardline_100, defteam,
           LEAD(posteam)      OVER w AS next_team,
           LEAD(yardline_100) OVER w AS next_yardline
    FROM plays
    WHERE down IS NOT NULL
    WINDOW w AS (PARTITION BY game_id, (qtr <= 2), (qtr > 4) ORDER BY play_id)
)
SELECT (yardline_100 / 5) * 5 AS punt_from,
       COUNT(*) AS punts,
       ROUND(AVG(next_yardline), 1) AS opponent_yards_to_score
FROM ordered
WHERE season <= 2022
  AND play_type = 'punt'
  AND next_team = defteam
GROUP BY 1
ORDER BY 1;