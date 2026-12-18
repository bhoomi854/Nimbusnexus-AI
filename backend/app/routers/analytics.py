from fastapi import APIRouter, Query, HTTPException
from typing import Annotated, Literal
from app.schemas.analytics import Period, Summary, Metric
from app.services.analytics_service import stats, correlation
from app.services.unusual_service import events
from app.repositories.city_repository import require
from app.utils.constants import CITIES

router = APIRouter(prefix="/api/analytics")


def aggregate(kind):
    def endpoint(p: Period) -> list[Summary]:
        return stats(*p, kind)

    router.add_api_route("/" + kind, endpoint, methods=["GET"], name=kind)


for kind in ["overview", "daily", "monthly", "yearly", "data-quality"]:
    aggregate(kind)


@router.get("/seasonal")
def seasonal(
    p: Period,
    season: Literal["Winter", "Pre-monsoon", "Southwest monsoon", "Post-monsoon"]
    | None = None,
) -> list[Summary]:
    return [r for r in stats(*p, "seasonal") if not season or r["period"] == season]


@router.get("/comparison")
def compare(
    p: Period,
    city_ids: Annotated[list[int] | None, Query(max_length=len(CITIES))] = None,
    parameter: Metric = "temperature",
) -> list[Summary]:
    result = []
    selected = city_ids if city_ids is not None else [c["city_id"] for c in CITIES]
    for i in dict.fromkeys(selected):
        require(i)
        result.extend(stats(i, *p[1:], "overview"))
    return result


@router.get("/correlation")
def paired(p: Period, parameter: Metric = "humidity") -> dict:
    return correlation(*p, parameter)


@router.get("/unusual")
def unusual(
    p: Period,
    hot: float = Query(38, ge=-60, le=65),
    cold: float = Query(15, ge=-60, le=65),
    threshold: float = Query(50, gt=0, le=24000),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    search: str = Query("", max_length=80),
) -> dict:
    if cold >= hot:
        raise HTTPException(422, "Cold threshold must be below hot threshold")
    rows = [
        r
        for r in events(stats(*p, "daily"), hot, cold, threshold)
        if search.lower() in str(r).lower()
    ]
    return dict(total=len(rows), items=rows[(page - 1) * page_size : page * page_size])
