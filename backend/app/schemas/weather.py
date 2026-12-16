from pydantic import BaseModel
from datetime import datetime


class Weather(BaseModel):
    city_id: int
    timestamp: datetime
    temperature: float | None = None
    humidity: float | None = None
    precipitation: float | None = None
    wind_speed: float | None = None
    surface_pressure: float | None = None


class Current(Weather):
    condition: str


class History(BaseModel):
    total: int
    items: list[Weather]
