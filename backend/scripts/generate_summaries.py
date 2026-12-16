from datetime import date
from app.database import database, run
from app.services.analytics_service import summarize, days
from app.services.unusual_service import events
from app.repositories.weather_repository import upsert
from app.repositories.city_repository import require
from app.utils.constants import CITIES


def main():
    for c in CITIES:
        i = c["city_id"]
        require(i)
        a = date(2016, 1, 1)
        b = date(2025, 12, 31)
        source = list(days(i, a, b))
        daily = summarize(i, a, b, "daily", source)
        monthly = summarize(i, a, b, "monthly", source)
        print(
            c["name"],
            upsert(
                "daily_summary",
                [dict(r, date=r["period"]) for r in daily],
                "city_id date",
            ),
        )
        print(
            upsert(
                "monthly_summary",
                [
                    dict(r, year=int(r["period"][:4]), month=int(r["period"][5:]))
                    for r in monthly
                ],
                "city_id year month",
            )
        )
        indicators = list(events(daily))
        print(upsert("unusual_weather", indicators, "city_id date event_type"))
        wanted = {(r["date"], r["event_type"]) for r in indicators}
        for old in database().unusual_weather.find({"city_id": i}):
            if (old["date"], old["event_type"]) not in wanted:
                database().unusual_weather.delete_one({"_id": old["_id"]})


if __name__ == "__main__":
    run(main)
