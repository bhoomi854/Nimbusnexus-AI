from app.database import database, run
from app.models import city, weather, summary, unusual_weather

collections = {
    "cities": (city.schema, "city_id"),
    "weather_records": (weather.schema, "city_id timestamp"),
    "daily_summary": (summary.daily, "city_id date"),
    "monthly_summary": (summary.monthly, "city_id year month"),
    "unusual_weather": (unusual_weather.schema, "city_id date event_type"),
}


def indexes():
    for name, (_, keys) in collections.items():
        database()[name].create_index([(k, 1) for k in keys.split()], unique=True)


if __name__ == "__main__":
    run(indexes)
