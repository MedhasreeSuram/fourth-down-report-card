import numpy as np
import pandas as pd

from train_wp import ENGINEERED, add_features, logistic, read_plays

plays = add_features(read_plays())
train = plays[plays["season"] <= 2022]
valid = plays[plays["season"] == 2023]

model = logistic()
model.fit(train[ENGINEERED], train["posteam_won"])

table = pd.DataFrame({
    "predicted": model.predict_proba(valid[ENGINEERED])[:, 1],
    "actual": valid["posteam_won"].to_numpy(),
})
table["bucket"] = pd.cut(table["predicted"], bins=np.linspace(0, 1, 11))

summary = table.groupby("bucket", observed=True).agg(
    predicted=("predicted", "mean"),
    actual=("actual", "mean"),
    plays=("actual", "size"),
)
print(summary.round(3))
