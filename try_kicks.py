import joblib
import pandas as pd

model = joblib.load("models/field_goal.joblib")

yards_to_score = 27
kick_distance = yards_to_score + 18

kicks = pd.DataFrame({"kick_distance": [kick_distance]})
print(model.predict_proba(kicks)[:, 1])