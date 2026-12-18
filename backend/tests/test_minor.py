import pytest
import csv
import io
from datetime import date
import pandas as pd
from fastapi.testclient import TestClient
from app.main import app
from app.config import ROOT
from app.schemas import analytics
from app.routers import analytics as routes
from app.services import analytics_service as service
from app.services.preprocessing import clean
from app.utils.constants import CITIES, FIELDS


@pytest.fixture
def sample(monkeypatch):
    """Use real archive rows at the repository boundary in tests only."""
    frames = {}
    for c in CITIES:
        path = ROOT / "samples" / f"{c['name']}_2016-01-01_2016-01-07.csv"
        if not path.exists():
            continue
        frame, info = clean(pd.read_csv(path), date(2016, 1, 1), date(2016, 1, 7))
        assert info["accepted"] == 168 and not frame.isna().any().any()
        frames[c["city_id"]] = frame

    def days(i, a, b, rolling=False):
        if i not in frames:
            return
        for d, part in frames[i].groupby(frames[i].timestamp.dt.floor("D")):
            if not a <= d.date() <= b:
                continue
            row = dict(
                _id=d.to_pydatetime(),
                lo=float(part.temperature.min()),
                hi=float(part.temperature.max()),
                records=len(part),
                valid=len(part.dropna()),
            )
            for k in FIELDS:
                row[k + "_n"] = int(part[k].count())
                row[k] = float(
                    part[k].sum() if k == "precipitation" else part[k].mean()
                )
            yield row

    monkeypatch.setattr(service, "days", days)
    monkeypatch.setattr(analytics, "require", lambda i: None)
    monkeypatch.setattr(routes, "require", lambda i: None)
    return frames


period = dict(start_date="2016-01-01", end_date="2016-01-07")
pytestmark = pytest.mark.usefixtures("weather_unit")
client = TestClient(app)


def test_comparison(sample):
    result = client.get("/api/analytics/comparison", params=period)
    assert result.status_code == 200
    assert len(result.json()) == len(CITIES) == 10
    for row in result.json():
        if row["city_id"] not in sample:
            assert row["records"] == 0
            continue
        frame = sample[row["city_id"]]
        assert row["avg_temperature"] == pytest.approx(
            frame.temperature.mean(), abs=0.0001
        )
        assert row["total_rainfall"] == pytest.approx(frame.precipitation.sum())
        assert row["completeness_percentage"] == 100


@pytest.mark.parametrize("city", [1, 2, 3])
def test_daily_export(sample, city):
    p = dict(period, city_id=city)
    daily = client.get("/api/analytics/daily", params=p).json()
    assert len(daily) == 7
    result = client.get(
        "/api/reports/download", params=dict(p, kind="daily", parameter="temperature")
    )
    rows = list(csv.reader(io.StringIO(result.text)))
    assert len(rows) == 8
    assert float(rows[1][2]) == pytest.approx(
        sample[city].temperature.iloc[:24].mean(), abs=0.0001
    )
    assert rows[1][0] == CITIES[city - 1]["name"]
    assert rows[1][1] == "2016-01-01"
