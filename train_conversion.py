"""Chance that a team going for it gets the first down (or touchdown)."""
import numpy as np
import pandas as pd
import psycopg
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss

QUERY = """
SELECT season, down, ydstogo, yardline_100,
       (yards_gained >= ydstogo)::int AS converted
FROM plays
WHERE season BETWEEN 2013 AND 2023
  AND down IN (3, 4)
  AND play_type IN ('run', 'pass')
  AND ydstogo > 0
  AND yards_gained IS NOT NULL
  AND yardline_100 IS NOT NULL
"""

FEATURES = ["ydstogo", "log_ydstogo", "yardline_100"]


def read_plays():
    with psycopg.connect("host=localhost dbname=fourthdown user=postgres") as conn:
        cur = conn.execute(QUERY)
        names = [column.name for column in cur.description]
        plays = pd.DataFrame(cur.fetchall(), columns=names)
    # Going from 1 to 2 yards matters more than going from 11 to 12.
    plays["log_ydstogo"] = np.log(plays["ydstogo"])
    return plays


def main():
    plays = read_plays()
    train = plays[plays["season"] <= 2022]
    valid = plays[(plays["season"] == 2023) & (plays["down"] == 4)]
    truth = valid["converted"]

    training_sets = {
        "4th downs only": train[train["down"] == 4],
        "3rd and 4th downs": train,
    }

    print(f"validation: {len(valid)} fourth-down attempts in 2023")
    print(f"{'trained on':<20}{'plays':>8}{'Brier':>8}{'log loss':>10}")
    rate = training_sets["4th downs only"]["converted"].mean()
    guess = np.full(len(valid), rate)
    print(f"{'same guess always':<20}{'':>8}{brier_score_loss(truth, guess):>8.4f}"
          f"{log_loss(truth, guess):>10.4f}")
    for name, data in training_sets.items():
        model = LogisticRegression(max_iter=1000)
        model.fit(data[FEATURES], data["converted"])
        prob = model.predict_proba(valid[FEATURES])[:, 1]
        print(f"{name:<20}{len(data):>8}{brier_score_loss(truth, prob):>8.4f}"
              f"{log_loss(truth, prob):>10.4f}")

    model = LogisticRegression(max_iter=1000)
    model.fit(train[FEATURES], train["converted"])

    examples = pd.DataFrame({
        "ydstogo": [1, 5, 10],
        "yardline_100": [40, 40, 40],
    })
    examples["log_ydstogo"] = np.log(examples["ydstogo"])        # fill this in
    chances = model.predict_proba(examples[FEATURES])[:, 1]                        # fill this in
    print(chances)



if __name__ == "__main__":
    main()