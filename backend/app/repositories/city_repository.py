from app.database import database
from app.utils.constants import CITIES


def seed():
    for c in CITIES:
        database().cities.update_one(
            {"city_id": c["city_id"]}, {"$set": c}, upsert=True
        )


def cities():
    return list(database().cities.find({}, {"_id": 0}).sort("city_id"))


def require(i):
    if i not in {city["city_id"] for city in CITIES} or not database().cities.find_one(
        {"city_id": i}
    ):
        raise ValueError("Unknown or unseeded city")
