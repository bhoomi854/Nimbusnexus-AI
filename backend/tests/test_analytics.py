from datetime import date, datetime
from app.services import analytics_service as svc
from app.services.unusual_service import events
from app.utils.constants import SEASONS, FIELDS, IST
from app.repositories.analytics_repository import daily_pipeline

a = date(2016, 1, 1)
b = date(2016, 1, 2)


def row(day, n, temp, rain):
    r = dict(
        _id=datetime(2016, 1, day, tzinfo=IST), records=n, valid=0, lo=temp, hi=temp
    )
    for k in FIELDS:
        r[k] = temp
        r[k + "_n"] = n
    r.update(precipitation=rain or 0, precipitation_n=0 if rain is None else n)
    return r


def test_rain_and_mean():
    rows = [row(1, 1, 40, None), row(2, 3, 20, 4)]
    daily = svc.summarize(1, a, b, "daily", rows)
    assert daily[0]["total_rainfall"] is None
    assert list(events(daily))[0]["event_type"] == "Hot day"
    total = svc.summarize(1, a, b, "overview", rows)[0]
    assert (
        total["avg_temperature"] == 25
        and total["total_rainfall"] == 4
        and total["rainy_days"] == 1
    )
    assert total["rainfall_incomplete"] and total["missing_hours"] == 44


def test_seasons():
    assert [svc.season(x) for x in range(1, 13)] == [
        SEASONS[i] for i in [0, 0, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3]
    ]


def test_pipeline():
    pipeline = daily_pipeline(1, a, b, True)
    assert (
        "$setWindowFields" in pipeline[2]
        and pipeline[1]["$group"]["_id"]["$dateTrunc"]["timezone"] == "Asia/Kolkata"
    )


def test_pairs(monkeypatch):
    monkeypatch.setattr(
        svc,
        "pairs",
        lambda *args: [dict(temperature=n, humidity=10 - n) for n in range(4)],
    )
    assert svc.correlation(1, a, b, "humidity")["pearson"] == -1
