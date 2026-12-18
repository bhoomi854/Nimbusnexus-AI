"""Weather checks using a temporary account after the three sample imports."""

from fastapi.testclient import TestClient
from app.main import app
from scripts.qa_session import verified_session
import csv
import io


def check():
    with TestClient(app) as api, verified_session(api):

        def get(path, **params):
            r = api.get(path, params=params)
            r.raise_for_status()
            return r

        get("/health/db")
        assert len(get("/api/cities").json()) == 10
        period = dict(start_date="2016-01-01", end_date="2016-01-07")
        rows = get(
            "/api/analytics/comparison",
            **period,
            city_ids=[1, 2, 3],
        ).json()
        assert len(rows) == 3
        for row in rows:
            p = dict(period, city_id=row["city_id"])
            assert row["records"] == 168
            history = get("/api/weather/historical", **p, page_size=25).json()
            assert history["total"] == 168 and len(history["items"]) == 25
            daily = get("/api/analytics/daily", **p).json()
            assert len(daily) == 7 and "rolling_7" in daily[-1]
            for kind in [
                "overview",
                "monthly",
                "yearly",
                "seasonal",
                "correlation",
                "unusual",
                "data-quality",
            ]:
                get("/api/analytics/" + kind, **p)
            exported = get("/api/reports/download", **p).text
            assert len(list(csv.reader(io.StringIO(exported)))) == 169
            print("Verified", row["city_id"], row["records"], "hours")


if __name__ == "__main__":
    check()
