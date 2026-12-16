import pandas as pd
from app.config import ROOT
from app.database import run, database
from app.repositories.weather_repository import load, match
from scripts.collect_data import options, batches
from app.services.preprocessing import clean


def main():
    for c, start, end, name in batches(options()):
        df, stats = clean(pd.read_csv(ROOT / "data/raw" / name), start, end)
        i = c["city_id"]
        if "2016-01-01_2016-01-07" in name and len(df) != 168:
            raise ValueError("Incomplete verification sample")
        if df.empty:
            raise ValueError("No valid timestamps")
        print(name, stats, load(i, df))
        count = database().weather_records.count_documents(match(i, start, end))
        print("Stored hours", count)
        if count < len(df):
            raise ValueError("Incomplete write")


if __name__ == "__main__":
    run(main)
