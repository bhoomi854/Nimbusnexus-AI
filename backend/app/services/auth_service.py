import hashlib, hmac, secrets, time
from collections import deque, OrderedDict
from threading import Lock, BoundedSemaphore
from argon2 import PasswordHasher, Type
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import Request, Response, HTTPException
import jwt
from app.config import settings
from app.repositories import user_repository as users

secure = settings.app_env.lower() not in {"development", "test"}
cookie = ("__Host-" if secure else "") + "nimbus_session"
csrf_cookie = ("__Host-" if secure else "") + "nimbus_csrf"
issuer = "nimbusnexus-api"
audience = "nimbusnexus-web"
hasher = PasswordHasher(type=Type.ID, time_cost=3, memory_cost=65536, parallelism=2)
dummy = hasher.hash(secrets.token_urlsafe(32))
slots = BoundedSemaphore(3)
attempts = OrderedDict()
lock = Lock()


def key():
    secret = settings.auth_secret.get_secret_value()
    if len(secret) < 43 or len(set(secret)) < 15:
        raise RuntimeError(
            "Run python -m scripts.prepare_auth to configure a random signing key."
        )
    if secure and not settings.frontend_origin.startswith("https://"):
        raise RuntimeError("Production requires an HTTPS frontend origin")
    return secret.encode()


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def limit(bucket, maximum):
    now = time.monotonic()
    with lock:
        q = attempts.setdefault(bucket, deque())
        attempts.move_to_end(bucket)
        while len(attempts) > 10000:
            attempts.popitem(last=False)
        while q and q[0] <= now - 600:
            q.popleft()
        if len(q) >= maximum:
            raise HTTPException(
                429,
                "Too many attempts. Please try again later.",
                headers={"Retry-After": str(int(q[0] + 600 - now) + 1)},
            )
        q.append(now)


def throttle(request: Request):
    limit(("ip", request.client.host if request.client else "unknown"), 30)


def hash_password(password):
    if not slots.acquire(False):
        raise HTTPException(429, "Please try again shortly.")
    try:
        return hasher.hash(password)
    finally:
        slots.release()


def verify(user, password):
    if not slots.acquire(False):
        raise HTTPException(429, "Please try again shortly.")
    try:
        try:
            return hasher.verify(
                user["password_hash"] if user else dummy, password
            ) and bool(user)
        except (VerificationError, InvalidHashError):
            return False
    finally:
        slots.release()


def set_cookie(response, name, value, ttl):
    response.set_cookie(
        name,
        value,
        max_age=ttl,
        path="/",
        httponly=True,
        secure=secure,
        samesite="strict",
    )


def csrf_token(request: Request, response: Response):
    nonce = secrets.token_urlsafe(32)
    set_cookie(response, csrf_cookie, nonce, 600)
    return {"token": signature(nonce, request.cookies.get(cookie, ""))}


def signature(nonce, session):
    return hmac.new(
        key(), ("csrf:" + nonce + ":" + digest(session)).encode(), hashlib.sha256
    ).hexdigest()


def csrf(request: Request):
    nonce = request.cookies.get(csrf_cookie)
    token = request.headers.get("x-csrf-token", "")
    if (
        request.headers.get("origin") != settings.frontend_origin
        or not nonce
        or not hmac.compare_digest(
            token.encode(), signature(nonce, request.cookies.get(cookie, "")).encode()
        )
    ):
        raise HTTPException(403, "Form expired. Please try again.")


def issue(user, response):
    now = int(time.time())
    exp = now + settings.session_seconds
    jti = secrets.token_urlsafe(32)
    claims = dict(
        iss=issuer, aud=audience, sub=str(user["_id"]), iat=now, exp=exp, jti=jti
    )
    token = jwt.encode(claims, key(), algorithm="HS256")
    if not users.add_session(user["_id"], digest(jti)):
        raise HTTPException(401, "Please sign in again.")
    set_cookie(response, cookie, token, settings.session_seconds)
    return dict(name=user["name"], email=user["email"], expires_at=exp)


def authenticated(request: Request):
    token = request.cookies.get(cookie)
    if token:
        try:
            claims = jwt.decode(
                token,
                key(),
                algorithms=["HS256"],
                issuer=issuer,
                audience=audience,
                options={"require": ["sub", "iat", "exp", "jti", "iss", "aud"]},
            )
            session = digest(claims["jti"])
            user = users.active(claims["sub"], session)
            if user:
                request.state.session = (claims["sub"], session)
                return dict(**user, expires_at=claims["exp"])
        except jwt.InvalidTokenError:
            pass
    raise HTTPException(401, "Please sign in to continue.")
