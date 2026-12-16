from .weather_repository import records
from app.services.analytics_service import stats


def report_rows(p, kind):
    if kind == "hourly":
        yield from records(*p).batch_size(500)
    else:
        yield from stats(*p, kind)
