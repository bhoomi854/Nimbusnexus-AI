import requests, time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from datetime import datetime
from app.utils.constants import IST, SOURCE, FIELDS, UNITS
from app.config import settings


def fetch(url, c, **params):
    with requests.Session() as s:
        s.mount(
            "https://",
            HTTPAdapter(
                max_retries=Retry(
                    total=2,
                    backoff_factor=1,
                    status_forcelist=[500, 502, 503, 504],
                    respect_retry_after_header=False,
                )
            ),
        )
        r = s.get(
            url,
            params=dict(
                latitude=c["latitude"],
                longitude=c["longitude"],
                timezone="Asia/Kolkata",
                **params,
            ),
            timeout=(6, 40),
        )
        r.raise_for_status()
        return r.json()


def condition(code):
    for codes, name in [
        ([0], "Clear sky"),
        ([1], "Mainly clear"),
        ([2], "Partly cloudy"),
        ([3], "Overcast"),
        ([45, 48], "Fog"),
        ([51, 53, 55], "Drizzle"),
        ([56, 57], "Freezing drizzle"),
        ([61, 63, 65], "Rain"),
        ([66, 67], "Freezing rain"),
        ([71, 73, 75, 77, 85, 86], "Snow"),
        ([80, 81, 82], "Rain showers"),
        ([95, 96, 99], "Thunderstorm"),
    ]:
        if code in codes:
            return name
    return "Unknown"


cache = {}


def current(c):
    key = c["city_id"]
    # Do not reuse a previous quarter-hour when comparing live cities.
    now = time.time()
    if (
        key not in cache
        or now - cache[key][0] >= 300
        or cache[key][1]["timestamp"].timestamp() // 900 != now // 900
    ):
        data = fetch(
            settings.open_meteo_forecast_url,
            c,
            current=",".join(SOURCE + ["weather_code"]),
        )
        row = data["current"]
        if [data["current_units"][k] for k in SOURCE] != UNITS:
            raise ValueError()
        cache[key] = (
            time.time(),
            dict(
                city_id=key,
                timestamp=datetime.fromisoformat(row["time"]).replace(tzinfo=IST),
                condition=condition(row["weather_code"]),
                **{f: row[k] for f, k in zip(FIELDS, SOURCE)},
            ),
        )
    result = cache[key][1]
    if not -60 <= (datetime.now(IST) - result["timestamp"]).total_seconds() < 3600:
        raise ValueError()
    return result
