def events(rows, hot=38, cold=15, rain=50):
    for r in reversed(rows):
        for key, name, t, unit in [
            ("max_temperature", "Hot day", hot, "°C"),
            ("min_temperature", "Cold day", cold, "°C"),
            ("total_rainfall", "High rainfall", rain, "mm"),
        ]:
            v = r[key]
            if v is not None and (v <= t if name == "Cold day" else v >= t):
                yield dict(
                    city_id=r["city_id"],
                    date=r["period"],
                    event_type=name,
                    observed_value=v,
                    threshold=t,
                    description=f"{name} · {v:g} {unit} {'≤' if name == 'Cold day' else '≥'} {t:g} {unit}"
                    + (
                        " (partial rainfall)"
                        if unit == "mm" and r["rainfall_incomplete"]
                        else ""
                    ),
                )
