from pydantic import BaseModel


class City(BaseModel):
    city_id: int
    name: str
    state: str
    latitude: float
    longitude: float
