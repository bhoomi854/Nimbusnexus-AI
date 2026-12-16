import os
import secrets
import time
import pytest
from fastapi.testclient import TestClient
from app.config import settings
from app.main import app
from app.services import auth_service as auth
from app.repositories import user_repository as users
from app.database import database


def test_protected():
    client = TestClient(app)
    for route in [
        "cities",
        "locations",
        "analytics/monthly",
        "weather/current",
        "reports/download",
        "auth/me",
    ]:
        assert client.get("/api/" + route).status_code == 401
    assert client.post("/api/auth/login", json={}).status_code == 403


def test_limit(monkeypatch):
    monkeypatch.setattr(auth, "attempts", auth.OrderedDict())
    auth.limit("unit", 1)
    with pytest.raises(auth.HTTPException) as exc:
        auth.limit("unit", 1)
    assert exc.value.status_code == 429


@pytest.mark.skipif(
    os.getenv("RUN_ATLAS_TESTS") != "1", reason="Requires nimbusnexus_test"
)
def test_account(monkeypatch):
    monkeypatch.setattr(settings, "mongodb_db_name", "nimbusnexus_test")
    assert database().name == "nimbusnexus_test"
    users.initialize()
    client = TestClient(app, base_url="https://testserver")
    email = secrets.token_hex(12) + "@example.com"
    password = secrets.token_urlsafe(30)
    account = dict(
        name="Test Member",
        email=email.upper(),
        password=password,
        confirm_password=password,
    )
    login = dict(email=email, password=password)

    def post(action, body):
        token = client.get("/api/auth/csrf").json()["token"]
        return client.post(
            "/api/auth/" + action,
            json=body,
            headers={"Origin": settings.frontend_origin, "X-CSRF-Token": token},
        )

    assert (
        post(
            "signup", dict(account, password="short", confirm_password="short")
        ).status_code
        == 422
    )
    assert post("signup", dict(account, confirm_password="mismatch")).status_code == 422
    assert post("signup", dict(account, email="bad")).status_code == 422
    r = post("signup", account)
    assert r.status_code == 201 and r.json()["email"] == email
    assert (
        "httponly" in r.headers["set-cookie"].lower()
        and "samesite=strict" in r.headers["set-cookie"].lower()
    )
    stored = users.lookup(email)
    assert stored["password_hash"].startswith("$argon2id$") and "password" not in stored
    assert post("signup", dict(account, email=email)).status_code == 409
    assert client.get("/api/cities").status_code == 200
    assert client.post("/api/auth/logout").status_code == 415
    assert client.post("/api/auth/logout", json={}).status_code == 403
    assert post("logout", {}).status_code == 200
    assert not users.lookup(email)["sessions"]
    assert client.get("/api/auth/me").status_code == 401
    assert post("login", dict(login, password="incorrect")).status_code == 401
    assert post("login", login).status_code == 200
    assert client.get("/api/auth/me").json()["name"] == "Test Member"
    monkeypatch.setattr(settings, "session_seconds", 1)
    assert post("login", login).status_code == 200
    time.sleep(1.2)
    assert client.get("/api/auth/me").status_code == 401


def test_secure_cookie(monkeypatch):
    from fastapi import Response

    monkeypatch.setattr(auth, "secure", True)
    response = Response()
    auth.set_cookie(response, "__Host-nimbus_session", "fixture", 60)
    parts = response.headers["set-cookie"].lower().split("; ")
    assert {"secure", "httponly", "samesite=strict", "path=/"} <= set(parts)
    assert not any(part.startswith("domain=") for part in parts)


def test_validation_redaction():
    c = TestClient(app)
    csrf = c.get("/api/auth/csrf").json()["token"]
    secret = secrets.token_urlsafe(20)
    r = c.post(
        "/api/auth/signup",
        json={"password": secret},
        headers={"Origin": settings.frontend_origin, "X-CSRF-Token": csrf},
    )
    assert r.status_code == 422 and secret not in r.text


def test_throttled_response(monkeypatch):
    monkeypatch.setattr(auth, "attempts", auth.OrderedDict())
    c = TestClient(app)
    for _ in range(30):
        auth.limit(("ip", "testclient"), 30)
    csrf = c.get("/api/auth/csrf").json()["token"]
    r = c.post(
        "/api/auth/login",
        json={},
        headers={"Origin": settings.frontend_origin, "X-CSRF-Token": csrf},
    )
    assert r.status_code == 429 and int(r.headers["retry-after"]) > 0
