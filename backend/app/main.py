from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pymongo.errors import PyMongoError
from .config import settings
from .database import close, Unavailable, ping
from .routers import cities, weather, analytics, reports
from starlette.concurrency import run_in_threadpool


@asynccontextmanager
async def lifecycle(app):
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
    CORSMiddleware, allow_origins=[settings.frontend_origin], allow_methods=["GET"]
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


@app.get("/api/locations")
def locations():
    from .utils.constants import CITIES

    return CITIES


for module in [cities, weather, analytics, reports]:
    app.include_router(module.router)
