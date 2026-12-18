from datetime import timedelta
import numpy as np
from app.utils.constants import FIELDS, SEASONS, IST
from app.repositories.analytics_repository import days, pairs


def season(m):
    if m in (12, 1, 2):
        return SEASONS[0]
    if m <= 5:
        return SEASONS[1]
    if m <= 9:
        return SEASONS[2]
    return SEASONS[3]


def summarize(i, a, b, kind, source):
    groups = {}
    for offset in range((b - a).days + 1):
        d = a + timedelta(days=offset)
        key = {
            "daily": d.isoformat(),
            "monthly": d.strftime("%Y-%m"),
            "yearly": str(d.year),
            "seasonal": season(d.month),
        }.get(kind, "Total")
        groups.setdefault(key, {"hours": 0, "rows": []})["hours"] += 24
        groups[key]["date"] = d
    for row in source:
        d = row["_id"].astimezone(IST).date()
        key = {
            "daily": d.isoformat(),
            "monthly": d.strftime("%Y-%m"),
            "yearly": str(d.year),
            "seasonal": season(d.month),
        }.get(kind, "Total")
        groups[key]["rows"].append(row)
    result = []
    for label, g in groups.items():
        rows = g["rows"]
        expected = g["hours"]
        if not rows and kind in ["daily", "monthly", "yearly"]:
            continue
        count = sum(r["records"] for r in rows)
        valid = sum(r["valid"] for r in rows)
        item = dict(
            city_id=i,
            period=label,
            records=count,
            missing_hours=expected - count,
            expected_record_count=expected,
            valid_record_count=valid,
            completeness_percentage=round(100 * valid / expected, 3),
            min_temperature=min(
                (r["lo"] for r in rows if r["lo"] is not None), default=None
            ),
            max_temperature=max(
                (r["hi"] for r in rows if r["hi"] is not None), default=None
            ),
            rainy_days=sum(r["precipitation"] > 0 for r in rows),
            rainfall_incomplete=sum(r["precipitation_n"] for r in rows) < expected,
        )
        for k, name in zip(
            FIELDS,
            [
                "avg_temperature",
                "avg_humidity",
                "total_rainfall",
                "avg_wind_speed",
                "avg_pressure",
            ],
        ):
            n = sum(r[k + "_n"] for r in rows)
            item[name] = (
                round(
                    sum(
                        r[k] * (1 if k == "precipitation" else r[k + "_n"])
                        for r in rows
                        if r[k] is not None
                    )
                    / (1 if k == "precipitation" else n),
                    4,
                )
                if n
                else None
            )
        if kind == "daily":
            item.update({k: v for k, v in rows[0].items() if k.startswith("rolling_")})
        if kind == "overview":
            points = [
                ((r["_id"].astimezone(IST).date() - a).days, r["temperature"])
                for r in rows
                if r["temperature"] is not None
            ]
            item["slope_per_day"] = (
                float(np.polyfit(*zip(*points), 1)[0]) if len(points) > 1 else None
            )
        if kind == "yearly" and result and int(label) == int(result[-1]["period"]) + 1:
            prev = result[-1]["avg_temperature"]
            cur = item["avg_temperature"]
            item["temperature_change"] = cur - prev if None not in (cur, prev) else None
        result.append(item)
    return result


def stats(i, a, b, kind):
    return summarize(i, a, b, kind, days(i, a, b, kind == "daily"))


def correlation(i, a, b, k):
    data = np.array([(r["temperature"], r[k]) for r in pairs(i, a, b, k)])
    return dict(
        pairs=len(data),
        parameter=k,
        pearson=float(np.corrcoef(data.T)[0, 1])
        if len(data) > 1 and np.all(np.std(data, axis=0) > 0)
        else None,
    )
