"""Load one NFL season of nflverse play-by-play into PostgreSQL.

Usage: python load.py 2025
"""
import sys
import urllib.request
from pathlib import Path

import pandas as pd
import psycopg

URL = ("https://github.com/nflverse/nflverse-data/releases/download/"
       "pbp/play_by_play_{season}.parquet")

TEXT = ["game_id", "season_type", "home_team", "away_team", "posteam",
        "defteam", "play_type", "field_goal_result"]
NUMBERS = ["play_id", "season", "week", "qtr", "down", "ydstogo",
           "yardline_100", "game_seconds_remaining", "score_differential",
           "posteam_timeouts_remaining", "defteam_timeouts_remaining",
           "yards_gained", "fourth_down_converted", "kick_distance", "result"]
COLUMNS = TEXT + NUMBERS


def download(season):
    path = Path("data") / f"pbp_{season}.parquet"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        part = path.with_suffix(".part")
        urllib.request.urlretrieve(URL.format(season=season), part)
        part.replace(path)  # a half-finished download never looks complete
    return path


def clean(path):
    plays = pd.read_parquet(path, columns=COLUMNS)
    plays[NUMBERS] = plays[NUMBERS].astype("Int64")  # integers that allow blanks
    plays = plays.astype(object)
    return plays.where(plays.notna(), None)


def load(plays, season):
    schema = Path("schema.sql").read_text()
    copy = f"COPY plays ({', '.join(COLUMNS)}) FROM STDIN"
    # One transaction: either the whole season is replaced or nothing changes.
    with psycopg.connect("host=localhost dbname=fourthdown user=postgres") as conn:
        conn.execute(schema)
        conn.execute("DELETE FROM plays WHERE season = %s", (season,))
        with conn.cursor() as cur:
            with cur.copy(copy) as stream:
                for row in plays.itertuples(index=False, name=None):
                    stream.write_row(row)


if __name__ == "__main__":
    season = int(sys.argv[1])
    plays = clean(download(season))
    load(plays, season)
    print(f"Loaded {len(plays)} plays for {season}")
