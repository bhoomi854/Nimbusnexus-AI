import pytest
from fastapi.testclient import TestClient
from app.main import app
from app import database
from app.repositories import city_repository
from app.routers import analytics as analytics_routes, weather
from app.schemas import analytics
from app.services import report_service
import requests

pytestmark = pytest.mark.usefixtures("weather_unit")
client = TestClient(app)


def test_health(monkeypatch):
    assert client.get("/health").status_code == 200

    def offline():
        raise database.Unavailable()

    monkeypatch.setattr(database, "database", offline)
    monkeypatch.setattr(city_repository, "database", offline)
    assert client.get("/health/db").status_code == 503
    assert client.get("/api/cities").status_code == 503


def test_validation():
    for query in [
        "start_date=2021-01-01&end_date=2019-01-01",
        "city_id=11",
        "start_date=2015-01-01",
        "city_id=$ne",
    ]:
        assert client.get("/api/weather/historical?" + query).status_code == 422


def test_comparison_supports_city_ten(monkeypatch):
    monkeypatch.setattr(analytics, "require", lambda city_id: None)
    monkeypatch.setattr(analytics_routes, "require", lambda city_id: None)
    monkeypatch.setattr(
        analytics_routes,
        "stats",
        lambda city_id, *args: [
            dict(
                city_id=city_id,
                period="Total",
                records=1,
                expected_record_count=1,
                completeness_percentage=100,
                avg_temperature=20,
                total_rainfall=0,
                rainfall_incomplete=False,
            )
        ],
    )
    response = client.get(
        "/api/analytics/comparison?city_id=10&city_ids=10"
    )
    assert response.status_code == 200
    assert response.json()[0]["city_id"] == 10


def test_provider(monkeypatch):
    def fail(c):
        raise requests.Timeout()

    monkeypatch.setattr(weather, "current", fail)
    assert client.get("/api/weather/current").status_code == 502


def test_report(monkeypatch):
    monkeypatch.setattr(analytics, "require", lambda i: None)
    monkeypatch.setattr(
        report_service,
        "report_rows",
        lambda *a: iter(
            [
                dict(
                    period="2016-01",
                    records=1,
                    valid_record_count=0,
                    expected_record_count=744,
                    completeness_percentage=0,
                    rainfall_incomplete=True,
                    total_rainfall=None,
                )
            ]
        ),
    )
    r = client.get("/api/reports/download?kind=monthly&parameter=precipitation")
    assert "Bengaluru,2016-01,,1,744,0,0,True" in r.text
    assert "attachment" in r.headers["Content-Disposition"]
    assert report_service.safe("=123").startswith("'")
