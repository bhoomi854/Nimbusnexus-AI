from unittest.mock import MagicMock
from bson import BSON
from app.repositories import weather_repository as repo


def test_bulk_boundaries(monkeypatch):
    db = MagicMock()
    monkeypatch.setattr(repo, "database", lambda: db)
    coll = db["weather_records"]
    session = coll.database.client.start_session.return_value.__enter__.return_value
    session.with_transaction.side_effect = lambda f: f(session)
    sizes = []

    def write(ops, **kwargs):
        assert kwargs["session"] == session
        sizes.append(len(ops))
        return MagicMock(upserted_count=len(ops), modified_count=0)

    coll.bulk_write.side_effect = write
    result = repo.upsert(
        "weather_records",
        ({"city_id": 1, "timestamp": i} for i in range(1001)),
        "city_id timestamp",
    )
    assert sizes == [500, 500, 1] and result["inserted"] == 1001


def test_bson_null(monkeypatch):
    import pandas as pd

    monkeypatch.setattr(repo, "require", lambda i: None)
    monkeypatch.setattr(repo, "upsert", lambda name, rows, keys: list(rows))
    row = repo.load(
        1,
        pd.DataFrame(
            [
                dict(
                    timestamp=pd.Timestamp("2016-01-01", tz="Asia/Kolkata"),
                    precipitation=float("nan"),
                )
            ]
        ),
    )[0]
    assert BSON.encode(row).decode()["precipitation"] is None
