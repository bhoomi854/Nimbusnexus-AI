from typing import Literal
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from app.schemas.analytics import Period, Metric
from app.services.report_service import export

router = APIRouter()


@router.get("/api/reports/download")
def download(
    p: Period,
    kind: Literal["hourly", "daily", "monthly", "yearly", "data-quality"] = "hourly",
    parameter: Metric | None = None,
):
    return StreamingResponse(
        export(p, kind, parameter),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=nimbus-{p[0]}-{kind}-{p[1]}-{p[2]}.csv"
        },
    )
