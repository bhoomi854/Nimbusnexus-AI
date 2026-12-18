"""Temporary-account verification of Atlas, stored summaries and running API."""

import csv
import io
from datetime import date
import requests
from scripts.qa_session import verified_session

client = requests.Session()
from app.database import database, ping, run
from app.repositories.city_repository import cities
from app.repositories.weather_repository import match
from app.utils.constants import CITIES, IST
from scripts.create_indexes import collections


def get(path, **params):
    response = client.get("http://127.0.0.1:8000/" + path, params=params, timeout=90)
    response.raise_for_status()
    return response


def check():
    ping()
    db = database()
    assert db.name == "nimbusnexus_db"
    assert get("health/db").json()["status"] == "connected"
    assert cities() == CITIES == get("api/cities").json()
    for name, (_, keys) in collections.items():
        col = db[name]
        assert col.options().get("validator"), name
        assert any(
            x.get("unique") and list(x["key"]) == keys.split()
            for x in col.list_indexes()
        ), name
    print("Verified Atlas ping, cities, validators and unique indexes")
    comparison = get("api/analytics/comparison").json()
    assert len(comparison) == len(CITIES) == 10
    for i in range(1, len(CITIES) + 1):
        p = {"city_id": i}
        q = match(i, date(2016, 1, 1), date(2025, 12, 31))
        hours = db.weather_records.count_documents(q)
        bounds = [
            db.weather_records.find_one(q, sort=[("timestamp", s)])["timestamp"]
            .astimezone(IST)
            .isoformat()
            for s in (1, -1)
        ]
        days = db.daily_summary.count_documents(p)
        months = db.monthly_summary.count_documents(p)
        events = db.unusual_weather.count_documents(p)
        print(CITIES[i - 1]["name"], hours, bounds, days, months, events, flush=True)
        assert hours == 87672 and days == 3653 and months == 120
        assert bounds == ["2016-01-01T00:00:00+05:30", "2025-12-31T23:00:00+05:30"]
        total = next(r for r in comparison if r["city_id"] == i)
        assert total["records"] == hours
        for kind, count in (("monthly", months), ("yearly", 10), ("seasonal", 4)):
            rows = get("api/analytics/" + kind, **p).json()
            assert len(rows) == count
            assert sum(r["records"] for r in rows) == hours
            assert (
                abs(
                    sum(r["total_rainfall"] or 0 for r in rows)
                    - total["total_rainfall"]
                )
                < 0.01
            )
        assert get("api/analytics/unusual", **p).json()["total"] == events
        assert get("api/weather/historical", **p, page_size=10).json()["total"] == hours
        csv_text = get("api/reports/download", kind="monthly", **p).text
        assert len(list(csv.reader(io.StringIO(csv_text)))) == months + 1
        print(
            "Verified API rollups, indicators, pagination, CSV. Completeness",
            total["completeness_percentage"],
            flush=True,
        )


if __name__ == "__main__":
    with client, verified_session(client, "http://127.0.0.1:8000"):
        run(check)
