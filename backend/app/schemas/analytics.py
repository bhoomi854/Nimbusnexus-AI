from datetime import date
from typing import Literal, Annotated
from fastapi import Query, HTTPException, Depends
from pydantic import BaseModel, ConfigDict
from app.repositories.city_repository import require
from app.utils.constants import CITIES

Metric = Literal[
    "temperature", "humidity", "precipitation", "wind_speed", "surface_pressure"
]
CityId = Annotated[int, Query(ge=1, le=max(city["city_id"] for city in CITIES))]


def period(
    city_id: CityId = 1,
    start_date: date = date(2016, 1, 1),
    end_date: date = date(2025, 12, 31),
):
    if not date(2016, 1, 1) <= start_date <= end_date <= date(2025, 12, 31):
        raise HTTPException(422, "Choose ordered dates within 2016–2025")
    require(city_id)
    return city_id, start_date, end_date


Period = Annotated[tuple, Depends(period)]


class Summary(BaseModel):
    model_config = ConfigDict(extra="allow")
    city_id: int
    period: str
    records: int
    expected_record_count: int
    completeness_percentage: float
    avg_temperature: float | None
    total_rainfall: float | None
    rainfall_incomplete: bool
