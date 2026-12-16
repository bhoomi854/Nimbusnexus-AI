import csv, io
from app.utils.constants import FIELDS, UNITS, IST, CITIES
from app.repositories.report_repository import report_rows


def safe(x):
    return (
        "'" + x
        if isinstance(x, str) and x.lstrip().startswith(("=", "+", "-", "@"))
        else x
    )


def export(p, kind, parameter):
    buf = io.StringIO()
    writer = csv.writer(buf)
    keys = (
        FIELDS
        if kind == "hourly"
        else [
            "avg_temperature",
            "avg_humidity",
            "total_rainfall",
            "avg_wind_speed",
            "avg_pressure",
        ]
    )
    idx = [FIELDS.index(parameter)] if parameter else range(5)
    quality = (
        ["complete_hour"]
        if kind == "hourly"
        else [
            "records",
            "expected_record_count",
            "valid_record_count",
            "completeness_percentage",
            "rainfall_incomplete",
        ]
    )
    writer.writerow(
        [
            "city",
            "period_IST",
            *[keys[j] + " (" + UNITS[j] + ")" for j in idx],
            *quality,
        ]
    )
    yield "\ufeff" + buf.getvalue()
    for r in report_rows(p, kind):
        buf.seek(0)
        buf.truncate()
        if kind == "hourly":
            r.update(
                period=r["timestamp"].astimezone(IST).isoformat(),
                complete_hour=all(r[k] != None for k in FIELDS),
            )
        else:
            if not r["records"]:
                continue
            if r["period"] == "Total":
                r["period"] = f"{p[1]} to {p[2]}"
        writer.writerow(
            [
                safe(CITIES[p[0] - 1]["name"]),
                safe(r["period"]),
                *[r[keys[j]] for j in idx],
                *[r[k] for k in quality],
            ]
        )
        yield buf.getvalue()
