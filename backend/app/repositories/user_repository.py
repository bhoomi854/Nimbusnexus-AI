from app.database import database
from datetime import datetime, timezone
from bson import ObjectId


def initialize():
    db = database()
    if "users" not in db.list_collection_names():
        from pymongo.errors import CollectionInvalid

        try:
            db.create_collection(
                "users",
                validator={
                    "$jsonSchema": {
                        "bsonType": "object",
                        "required": [
                            "name",
                            "email",
                            "password_hash",
                            "created_at",
                            "sessions",
                        ],
                        "properties": {
                            "name": {"bsonType": "string"},
                            "email": {"bsonType": "string"},
                            "password_hash": {
                                "bsonType": "string",
                                "pattern": r"^\$argon2id\$",
                            },
                            "created_at": {"bsonType": "date"},
                            "sessions": {
                                "bsonType": "array",
                                "items": {"bsonType": "string"},
                            },
                        },
                    }
                },
            )
        except CollectionInvalid:
            pass
    db.users.create_index("email", unique=True, name="normalized_email_unique")


def create(name, email, password_hash):
    doc = dict(
        name=name,
        email=email,
        password_hash=password_hash,
        created_at=datetime.now(timezone.utc),
        sessions=[],
    )
    database().users.insert_one(doc)
    return doc


def lookup(email):
    return database().users.find_one({"email": email})


def add_session(uid, digest):
    result = database().users.update_one(
        {"_id": uid}, {"$push": {"sessions": {"$each": [digest], "$slice": -5}}}
    )
    return result.matched_count == 1


def active(uid, digest):
    if not ObjectId.is_valid(uid):
        return None
    return database().users.find_one(
        {"_id": ObjectId(uid), "sessions": digest}, {"_id": 0, "email": 1, "name": 1}
    )


def revoke(uid, digest):
    database().users.update_one({"_id": ObjectId(uid)}, {"$pull": {"sessions": digest}})
