-- Training seasons only, so the test seasons stay unseen.

-- 1. Plays and games per season
SELECT season, COUNT(*) AS plays, COUNT(DISTINCT game_id) AS games
FROM plays WHERE season <= 2022 GROUP BY season ORDER BY season;

-- 2. How often do fourth-down attempts convert, by distance?
SELECT LEAST(ydstogo, 10) AS yards_to_go,
       COUNT(*) AS attempts,
       ROUND(AVG((yards_gained >= ydstogo OR fourth_down_converted = 1)::int), 3) AS naive_rate,
       ROUND(AVG(fourth_down_converted), 3) AS conversion_rate
FROM plays
WHERE season <= 2022 AND down = 4 AND play_type IN ('run', 'pass')
GROUP BY 1 ORDER BY 1;

-- 3. Field goals by kick distance
SELECT (kick_distance / 10) * 10 AS from_yards,
       COUNT(*) AS kicks,
       ROUND(AVG((field_goal_result = 'made')::int), 3) AS make_rate
FROM plays
WHERE season <= 2022 AND play_type = 'field_goal'
GROUP BY 1 ORDER BY 1;

-- 4. Missing values that would break a model
SELECT COUNT(*) FILTER (WHERE posteam IS NULL) AS no_posteam,
       COUNT(*) FILTER (WHERE down IS NULL) AS no_down,
       COUNT(*) FILTER (WHERE score_differential IS NULL) AS no_score,
       COUNT(*) AS total
FROM plays WHERE season <= 2022;
