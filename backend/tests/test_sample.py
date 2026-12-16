from app.config import ROOT
from app.services.preprocessing import clean
from app.utils.constants import IST
from app.repositories.weather_repository import match
from app.services.analytics_service import summarize
from datetime import date
from bson import BSON
import pandas as pd
import pytest


def test_downloaded_sample():
    path = ROOT / "samples/Bengaluru_2016-01-01_2016-01-07.csv"
    if not path.exists():
        pytest.skip("Collect sample first")
    a, b = date(2016, 1, 1), date(2016, 1, 7)
    frame, info = clean(pd.read_csv(path), a, b)
    assert info["accepted"] == 168
    assert frame.timestamp.min() == match(1, a, b)["timestamp"]["$gte"]
    rows = []
    for d, part in frame.groupby(frame.timestamp.dt.floor("D")):
        row = dict(
            _id=d.to_pydatetime(),
            lo=part.temperature.min(),
            hi=part.temperature.max(),
            valid=len(part.dropna()),
            records=len(part),
        )
        for k in part.columns[1:]:
            row[k + "_n"] = int(part[k].count())
            row[k] = float(part[k].sum() if k == "precipitation" else part[k].mean())
        rows.append(row)
    result = summarize(1, a, b, "overview", rows)[0]
    BSON.encode(result)
    assert result["avg_temperature"] == pytest.approx(
        frame.temperature.mean(), abs=0.0001
    )
    assert result["total_rainfall"] == pytest.approx(frame.precipitation.sum())
    assert result["records"] == 168 and rows[0]["_id"].astimezone(IST).date() == a
