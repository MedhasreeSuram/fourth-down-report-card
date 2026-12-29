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
