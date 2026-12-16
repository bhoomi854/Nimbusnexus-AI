from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI, Depends
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from .routers import auth
from .services.auth_service import authenticated, key
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pymongo.errors import PyMongoError
from .config import settings
from .database import close, Unavailable, ping
from .routers import cities, weather, analytics, reports
from starlette.concurrency import run_in_threadpool


@asynccontextmanager
async def lifecycle(app):
    key()
    try:
        await run_in_threadpool(ping)
    except (Unavailable, PyMongoError):
        logging.warning("atlas_available=false")
    try:
        yield
    finally:
        await run_in_threadpool(close)


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifecycle)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_methods=["GET", "POST"],
    allow_credentials=True,
    allow_headers=["Content-Type", "X-CSRF-Token"],
)


@app.exception_handler(Unavailable)
@app.exception_handler(PyMongoError)
async def unavailable(req, exc):
    return JSONResponse(
        {
            "detail": "Atlas unavailable. Check backend configuration and network access."
        },
        503,
    )


@app.exception_handler(ValueError)
async def invalid(req, exc):
    return JSONResponse({"detail": "Invalid input or city not seeded"}, 422)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/health/db")
def db_health() -> dict:
    ping()
    return {"status": "connected"}


@app.get("/api/locations", dependencies=[Depends(authenticated)])
def locations():
    from .utils.constants import CITIES

    return CITIES


for module in [cities, weather, analytics, reports]:
    app.include_router(module.router, dependencies=[Depends(authenticated)])

app.include_router(auth.router)


@app.exception_handler(RequestValidationError)
async def validation(request, exc):
    if request.url.path.startswith("/api/auth/"):
        return JSONResponse(
            {
                "detail": "Check the name, email and password fields. Use matching passphrases of 15-128 characters when registering."
            },
            422,
        )
    return await request_validation_exception_handler(request, exc)


@app.middleware("http")
async def private_response(request, call_next):
    if request.method == "POST" and request.url.path.startswith("/api/auth/"):
        size = request.headers.get("content-length")
        if not size or not size.isdecimal() or len(size) > 6 or int(size) > 8192:
            return JSONResponse({"detail": "Invalid form size."}, 413)
        if (
            request.headers.get("content-type", "").split(";")[0].strip().lower()
            != "application/json"
        ):
            return JSONResponse({"detail": "Please submit JSON."}, 415)
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "private, no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
    return response
