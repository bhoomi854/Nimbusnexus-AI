"""Exercise normal signup for CLI verification, then remove that exact fixture."""

from contextlib import contextmanager
import secrets
from uuid import uuid4
from app.config import settings
from app.database import database


@contextmanager
def verified_session(client, base=""):
    email = f"qa-{uuid4()}@example.com"
    password = secrets.token_urlsafe(36)
    path = base + "/api/auth/"
    token = client.get(path + "csrf", **({"timeout": 20} if base else {})).json()[
        "token"
    ]
    result = client.post(
        path + "signup",
        headers={"Origin": settings.frontend_origin, "X-CSRF-Token": token},
        json={
            "name": "Nimbus QA",
            "email": email,
            "password": password,
            "confirm_password": password,
        },
        **({"timeout": 30} if base else {}),
    )
    if result.status_code != 201:
        raise SystemExit(
            f"Verification account registration failed ({result.status_code})"
        )
    try:
        yield client
    finally:
        database().users.delete_one({"name": "Nimbus QA", "email": email})
