import argparse, json, logging, time
from datetime import date, datetime, timezone
import pandas as pd
from app.config import ROOT, settings
from app.utils.constants import CITIES, SOURCE, UNITS
from app.services.weather_service import fetch
from app.services.preprocessing import clean

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def options():
    p = argparse.ArgumentParser()
    p.add_argument("--sample", action="store_true")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--city", choices=[c["name"] for c in CITIES])
    p.add_argument("--start", type=date.fromisoformat, default=date(2016, 1, 1))
    p.add_argument("--end", type=date.fromisoformat, default=date(2025, 12, 31))
    a = p.parse_args()
    if a.sample:
        a.city = a.city or "Bengaluru"
        a.end = a.start + pd.Timedelta(days=6)
    if not date(2016, 1, 1) <= a.start <= a.end <= date(2025, 12, 31):
        p.error("Dates outside archive")
    return a


def batches(a):
    for c in CITIES:
        if a.city and c["name"] != a.city:
            continue
        for y in range(a.start.year, a.end.year + 1):
            start = max(a.start, date(y, 1, 1))
            end = min(a.end, date(y, 12, 31))
            yield c, start, end, f"{c['name']}_{start}_{end}.csv"


def collect(a):
    for folder in ["raw", "processed", "exports"]:
        (ROOT / "data" / folder).mkdir(parents=True, exist_ok=True)
    for c, start, end, name in batches(a):
        path = ROOT / "data/raw" / name
        meta = path.with_suffix(".json")
        logging.info("batch=%s", name)
        try:
            if a.resume and path.exists() and meta.exists():
                raw = pd.read_csv(path)
            else:
                obj = fetch(
                    settings.open_meteo_archive_url,
                    c,
                    start_date=start,
                    end_date=end,
                    hourly=",".join(SOURCE),
                )
                if [obj["hourly_units"][k] for k in SOURCE] != UNITS or obj[
                    "utc_offset_seconds"
                ] != 19800:
                    raise ValueError("Unexpected units or timezone")
                raw = pd.DataFrame(obj.pop("hourly"))
                raw.to_csv(path, index=False)
                meta.write_text(
                    json.dumps(
                        dict(
                            **obj,
                            city=c,
                            source=settings.open_meteo_archive_url,
                            retrieved=datetime.now(timezone.utc).isoformat(),
                        ),
                        indent=2,
                    )
                )
                time.sleep(2)
            df, stats = clean(raw, start, end)
            logging.info("%s", json.dumps(stats))
            if df.empty or df.iloc[:, 1:].isna().all().all():
                raise ValueError("No usable readings")
            df.to_csv(ROOT / "data/processed" / name, index=False)
        except Exception:
            logging.exception("Failed batch %s", name)
            raise


if __name__ == "__main__":
    collect(options())
