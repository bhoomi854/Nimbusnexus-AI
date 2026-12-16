from fastapi import APIRouter, Query, HTTPException
import requests
from app.schemas.weather import Current, History
from app.schemas.analytics import Period, CityId, Metric
from app.services.weather_service import current
from app.utils.constants import CITIES, IST
from app.repositories.weather_repository import records, match
from app.database import database

router = APIRouter(prefix="/api/weather")


@router.get("/current")
def live(city_id: CityId = 1) -> Current:
    try:
        return current(CITIES[city_id - 1])
    except (requests.RequestException, KeyError, TypeError, ValueError):
        raise HTTPException(502, "Current observation unavailable or stale") from None


@router.get("/historical", response_model=History, response_model_exclude_unset=True)
def history(
    p: Period,
    page: int = Query(1, ge=1, le=300000),
    page_size: int = Query(50, ge=1, le=500),
    parameter: Metric | None = None,
) -> dict:
    rows = list(records(*p).skip((page - 1) * page_size).limit(page_size))
    for r in rows:
        r["timestamp"] = r["timestamp"].astimezone(IST)
        if parameter:
            for k in list(r):
                if k not in ["timestamp", "city_id", parameter]:
                    del r[k]
    return dict(total=database().weather_records.count_documents(match(*p)), items=rows)
