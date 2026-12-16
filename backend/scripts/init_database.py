from app.database import database, run, ping
from scripts.create_indexes import collections, indexes
from app.repositories.city_repository import seed, cities


def init():
    ping()
    db = database()
    names = db.list_collection_names()
    for name, (fields, _) in collections.items():
        props = {k: {"bsonType": v} for k, v in fields.items()}
        props["city_id"]["enum"] = [1, 2, 3]
        validator = {
            "$jsonSchema": {
                "bsonType": "object",
                "required": list(fields),
                "properties": props,
            }
        }
        if name in names:
            db.command("collMod", name, validator=validator)
        else:
            db.create_collection(name, validator=validator)
    indexes()
    seed()
    print("Atlas initialized", list(collections), len(cities()), "cities")


if __name__ == "__main__":
    run(init)
