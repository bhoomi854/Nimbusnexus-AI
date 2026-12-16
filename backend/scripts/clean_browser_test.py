"""Remove only the short-lived browser fixture registered by this test run."""

from datetime import datetime, timedelta, timezone
import re, sys
from app.database import database, run


def cleanup():
    email = sys.stdin.read().strip()
    if not re.fullmatch("qa-[0-9a-f-]{36}@example.com", email):
        raise SystemExit(1)
    result = database().users.delete_one(
        {
            "name": "Nimbus QA",
            "email": email,
            "created_at": {"$gt": datetime.now(timezone.utc) - timedelta(minutes=20)},
        }
    )
    if not result.deleted_count:
        raise SystemExit(1)


if __name__ == "__main__":
    run(cleanup)
