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