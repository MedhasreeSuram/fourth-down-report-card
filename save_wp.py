"""Train the chosen win probability model once and save it to a file."""
from pathlib import Path

import joblib

from train_wp import ENGINEERED, add_features, logistic, read_plays

plays = add_features(read_plays())
train = plays[plays["season"] <= 2022]

model = logistic()
model.fit(train[ENGINEERED], train["posteam_won"])

Path("models").mkdir(exist_ok=True)
joblib.dump(model, "models/wp.joblib")
print("Saved models/wp.joblib")