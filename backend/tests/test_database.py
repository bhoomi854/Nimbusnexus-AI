import os, pytest
from app.database import ping, close, database
from app.config import settings
from scripts.init_database import init
from app.repositories.city_repository import cities
from app.repositories.weather_repository import load, records
from app.services.analytics_service import stats
from datetime import date
import pandas as pd
from pymongo.errors import DuplicateKeyError
from app.utils.constants import IST


@pytest.mark.skipif(
    "YOUR_CLUSTER" in settings.mongodb_uri.get_secret_value()
    or not settings.mongodb_uri.get_secret_value(),
    reason="Atlas not configured",
)
def test_ping():
    ping()


@pytest.mark.skipif(
    os.getenv("RUN_ATLAS_TESTS") != "1",
    reason="Requires isolated nimbusnexus_test access",
)
def test_isolated(monkeypatch):
    assert settings.mongodb_db_name != "nimbusnexus_test"
    monkeypatch.setattr(settings, "mongodb_db_name", "nimbusnexus_test")
    init()
    init()
    assert len(cities()) == 10
    d = date(2016, 1, 1)
    frame = pd.DataFrame(
        [
            dict(
                timestamp=pd.Timestamp(d, tz=IST),
                temperature=24.0,
                humidity=80.0,
                precipitation=None,
                wind_speed=2.0,
                surface_pressure=990.0,
            )
        ]
    )
    load(1, frame)
    assert load(1, frame)["inserted"] == 0
    doc = next(records(1, d, d))
    with pytest.raises(DuplicateKeyError):
        database().weather_records.insert_one(doc)
    assert stats(1, d, d, "daily")[0]["total_rainfall"] is None
    close()
