"""Chance that a field goal is made, based on kick distance."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import psycopg
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss

QUERY = """
SELECT season, kick_distance, (field_goal_result = 'made')::int AS made
FROM plays
WHERE season BETWEEN 2013 AND 2023
  AND play_type = 'field_goal'
  AND kick_distance IS NOT NULL
"""


def main():
    with psycopg.connect("host=localhost dbname=fourthdown user=postgres") as conn:
        kicks = pd.DataFrame(conn.execute(QUERY).fetchall(),
                             columns=["season", "kick_distance", "made"])
    train = kicks[kicks["season"] <= 2022]
    valid = kicks[kicks["season"] == 2023]

    model = LogisticRegression()
    model.fit(train[["kick_distance"]], train["made"])

    prob = model.predict_proba(valid[["kick_distance"]])[:, 1]
    guess = np.full(len(valid), train["made"].mean())
    print(f"train kicks: {len(train)}, 2023 kicks: {len(valid)}")
    for name, p in [("same guess always", guess), ("distance model", prob)]:
        print(f"{name:<20}Brier {brier_score_loss(valid['made'], p):.4f}  "
              f"log loss {log_loss(valid['made'], p):.4f}")

    Path("models").mkdir(exist_ok=True)
    joblib.dump(model, "models/field_goal.joblib")
    print("Saved models/field_goal.joblib")


if __name__ == "__main__":
    main()