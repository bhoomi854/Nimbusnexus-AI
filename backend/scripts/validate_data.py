from app.database import run, database
from app.repositories.weather_repository import match
from app.services.analytics_service import stats
from app.utils.constants import IST
from scripts.collect_data import options, batches


def main():
    total = 0
    for c, a, b, name in batches(options()):
        i = c["city_id"]
        q = match(i, a, b)
        r = stats(i, a, b, "overview")[0]
        total += r["records"]
        bounds = [
            database().weather_records.find_one(q, sort=[("timestamp", s)])
            for s in [1, -1]
        ]
        print(
            name, r, [v["timestamp"].astimezone(IST).isoformat() for v in bounds if v]
        )
    print("Total documents", total)


if __name__ == "__main__":
    run(main)
