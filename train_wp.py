"""Train and compare win probability models.

Trains on 2013-2022 and compares on 2023. The 2024-2025 seasons stay unused.
"""
import numpy as np
import pandas as pd
import psycopg
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

QUERY = """
SELECT season, score_differential, game_seconds_remaining, yardline_100,
       down, ydstogo, posteam_timeouts_remaining, defteam_timeouts_remaining,
       CASE
           WHEN posteam = home_team AND result > 0 THEN 1
           WHEN posteam = away_team AND result < 0 THEN 1
           ELSE 0
       END AS posteam_won
FROM plays
WHERE season BETWEEN 2013 AND 2023
  AND qtr <= 4
  AND result <> 0
  AND posteam IS NOT NULL
  AND down IS NOT NULL
  AND score_differential IS NOT NULL
  AND yardline_100 IS NOT NULL
  AND game_seconds_remaining IS NOT NULL
"""

BASIC = ["score_differential", "game_seconds_remaining", "yardline_100",
         "down", "ydstogo", "posteam_timeouts_remaining",
         "defteam_timeouts_remaining"]
ENGINEERED = BASIC + ["score_time_pressure"]


def read_plays():
    with psycopg.connect("host=localhost dbname=fourthdown user=postgres") as conn:
        cur = conn.execute(QUERY)
        names = [column.name for column in cur.description]
        return pd.DataFrame(cur.fetchall(), columns=names)


def add_features(plays):
    plays = plays.copy()
    # A lead matters more as the clock runs down.
    plays["score_time_pressure"] = (
        plays["score_differential"]
        / np.sqrt(plays["game_seconds_remaining"] + 1)
    )
    return plays


def logistic():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))


def main():
    plays = add_features(read_plays())
    train = plays[plays["season"] <= 2022]
    valid = plays[plays["season"] == 2023]
    print(f"train plays: {len(train)}, validation plays: {len(valid)}")

    models = {
        "logistic, basic": (logistic(), BASIC),
        "logistic, engineered": (logistic(), ENGINEERED),
        "gradient boosting": (
            HistGradientBoostingClassifier(
                learning_rate=0.03, max_iter=200, max_leaf_nodes=15,
                min_samples_leaf=500, early_stopping=False, random_state=0),
            ENGINEERED),
    }

    truth = valid["posteam_won"]
    guess = np.full(len(valid), train["posteam_won"].mean())
    print(f"{'model':<22}{'Brier':>8}{'log loss':>10}")
    print(f"{'same guess always':<22}{brier_score_loss(truth, guess):>8.4f}"
          f"{log_loss(truth, guess):>10.4f}")
    for name, (model, features) in models.items():
        model.fit(train[features], train["posteam_won"])
        prob = model.predict_proba(valid[features])[:, 1]
        print(f"{name:<22}{brier_score_loss(truth, prob):>8.4f}"
              f"{log_loss(truth, prob):>10.4f}")


if __name__ == "__main__":
    main()