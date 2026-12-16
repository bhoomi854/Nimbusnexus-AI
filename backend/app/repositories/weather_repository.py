from pymongo import UpdateOne
from app.database import database
from app.repositories.city_repository import require
from app.utils.constants import IST
from datetime import datetime, timedelta, time


def match(i, a, b):
    return {
        "city_id": i,
        "timestamp": {
            "$gte": datetime.combine(a, time.min, IST),
            "$lt": datetime.combine(b + timedelta(days=1), time.min, IST),
        },
    }


def records(i, a, b):
    return database().weather_records.find(match(i, a, b), {"_id": 0}).sort("timestamp")


def upsert(name, rows, keys):
    from itertools import islice

    coll = database()[name]
    source = iter(rows)
    inserted = updated = 0
    with coll.database.client.start_session() as session:
        while chunk := list(islice(source, 500)):
            batch = [
                UpdateOne({k: row[k] for k in keys.split()}, {"$set": row}, upsert=True)
                for row in chunk
            ]

            def write(s):
                return coll.bulk_write(batch, ordered=False, session=s)

            result = session.with_transaction(write)
            inserted += result.upserted_count
            updated += result.modified_count
    return dict(inserted=inserted, updated=updated)


def load(i, df):
    require(i)
    rows = (
        dict(row, city_id=i, timestamp=row["timestamp"].to_pydatetime())
        for row in df.astype(object).where(df.notna(), None).to_dict("records")
    )
    return upsert("weather_records", rows, "city_id timestamp")
