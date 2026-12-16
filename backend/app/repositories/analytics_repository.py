from app.database import database
from app.utils.constants import FIELDS
from .weather_repository import match


def daily_pipeline(i, a, b, rolling=False):
    group = {
        "_id": {
            "$dateTrunc": {
                "date": "$timestamp",
                "unit": "day",
                "timezone": "Asia/Kolkata",
            }
        },
        "lo": {"$min": "$temperature"},
        "hi": {"$max": "$temperature"},
        "records": {"$sum": 1},
        "valid": {
            "$sum": {
                "$cond": [{"$and": [{"$isNumber": "$" + k} for k in FIELDS]}, 1, 0]
            }
        },
    }
    for k in FIELDS:
        group[k] = {"$sum" if k == "precipitation" else "$avg": "$" + k}
        group[k + "_n"] = {"$sum": {"$cond": [{"$isNumber": "$" + k}, 1, 0]}}
    pipeline = [{"$match": match(i, a, b)}, {"$group": group}]
    if rolling:
        pipeline.append(
            {
                "$setWindowFields": {
                    "sortBy": {"_id": 1},
                    "output": {
                        "rolling_" + str(n): {
                            "$avg": "$temperature",
                            "window": {"range": [1 - n, 0], "unit": "day"},
                        }
                        for n in [7, 30]
                    },
                }
            }
        )
    return pipeline + [{"$sort": {"_id": 1}}]


def days(i, a, b, rolling=False):
    return database().weather_records.aggregate(
        daily_pipeline(i, a, b, rolling), allowDiskUse=True
    )


def pairs(i, a, b, k):
    return database().weather_records.find(
        {**match(i, a, b), "temperature": {"$type": "number"}, k: {"$type": "number"}},
        {"_id": 0, "temperature": 1, k: 1},
    )
