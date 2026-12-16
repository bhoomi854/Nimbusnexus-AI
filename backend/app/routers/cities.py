from fastapi import APIRouter, HTTPException
from app.schemas.city import City
from app.repositories.city_repository import cities

router = APIRouter()


@router.get("/api/cities")
def all_cities() -> list[City]:
    return cities()


@router.get("/api/cities/{city_id}")
def one(city_id: int) -> City:
    for c in cities():
        if c["city_id"] == city_id:
            return c
    raise HTTPException(404, "City not found")
