# Decisions

## Day 1: Loading play-by-play data (Dec 28)
- **PostgreSQL** over SQLite or files: the web backend will query it and it handles many readers.
- **Parquet** over CSV: smaller download and keeps column types.
- **23 columns** instead of all 372: only what I expect to need.
- **COPY** over row-by-row inserts: built for bulk loading.
- **Delete then load in one transaction:** safe to rerun, no duplicates.
- **Primary key (game_id, play_id):** play_id repeats across games.

## What if the loader crashes halfway?
A crash during the database load rolls back the transaction, so the old data stays. A crash during the download leaves only a `.part` file, and the next run downloads again.


## Day 2: Train/test split (Dec 29)
- Split by season (train 2013-2022, tune 2023, test 2024-2025). Plays from the same game share a final outcome, so a random play split would leak the answer and inflate accuracy. Splitting by game would fix that but splitting by season also tests what I care about: predicting future seasons.


## Day 3: Win Probability Model (Dec 30)

I chose engineered logistic regression because it performed nearly as well as gradient boosting while being easier to interpret.

2023 validation results:
- Brier score: 0.1602
- Log loss: 0.4781

## Calibration

The model is reasonably well calibrated on 2023. In the 50–60% bucket, it predicted a 54.7% win rate versus an actual 55.1%.

The largest gap was 3 percentage points, suggesting the probabilities are generally reliable for evaluating fourth-down decisions.


## Day 4: Saved model and conversion model (Dec 31)

- **Saved the win probability model** with joblib so other code can use it without retraining.
- **Logistic regression** for conversion, using yards to go, its log and field position.
- **Trained on 3rd and 4th downs** because 4th-down attempts are limited. Downside: the two situations are not identical.
- 2023 fourth downs only, log loss: 0.6130 (4th-only training: 0.6179; same guess always: 0.6923). The gain from adding 3rd downs is small.


## Day 5: Field goals and punts (Jan 1)

- **Field goals:** logistic regression on kick distance. 2023 log loss 0.3512 vs. 0.4088 for the same guess always.
- **Kick distance** is usually yards to score plus 18.
- **Punts:** average opponent field position by punt location, simple and backed by many punts.
- **Limits:** field goals ignore weather and kicker skill. The punt average skips plays where the punting team has the ball next (such as return touchdowns), and hides rare big plays.