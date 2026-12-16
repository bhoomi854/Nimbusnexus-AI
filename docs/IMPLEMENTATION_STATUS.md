# Minor Project verification · 16 December 2026

## Verified Atlas import

Database nimbusnexus_db responded to a real ping. The five collections cities, weather_records, daily_summary, monthly_summary and unusual_weather have validators and unique indexes. The three seeded city documents matched the configured IDs, names, states and coordinates. Reimporting the Bengaluru sample inserted zero additional records.

Coverage runs from 1 January 2016 at 00:00 through 31 December 2025 at 23:00 IST. The complete archive comprises 30 Open-Meteo city-year downloads. All expected hourly timestamps were present for each city. All five measures were populated.

|City|Hourly records|Daily summaries|Monthly summaries|Academic indicators|Completeness|
|---|---:|---:|---:|---:|---:|
|Bengaluru|87,672|3,653|120|251|100%|
|Chennai|87,672|3,653|120|100|100%|
|Hyderabad|87,672|3,653|120|377|100%|
|Total|263,016|10,959|360|728|100%|

The 504 bundled sample hours are included in these totals. The ZIP and Git bundle contain only the seven-day import inputs and source code with documentation, not Atlas credentials or the full archive.

## Integration results

- FastAPI restarted. /health and /health/db returned 200. The live comparison now refreshes prior-quarter-hour cache entries.
- Full-range monthly, yearly and seasonal aggregates matched hourly counts and rainfall totals. Event counts, paginated history and monthly CSV lengths were verified through the running API. The real seven-day API check covered all three cities and rolling averages.
- Independent Pandas calculations from local processed files matched the minimum, maximum and average temperature, total rainfall, average humidity, average wind and average pressure for every stored daily and monthly period. All three full-range temperature and humidity correlations matched.
- Chrome visited all eight pages at 375, 768, 1024 and 1440 pixels. Theme, city and date controls, five live chart metrics, historical pagination, aggregation changes, comparison filters and a 168-row browser CSV download were exercised.
- Pytest passed 17 tests including the actual Atlas ping. One test requiring isolated write access to nimbusnexus_test was skipped. A Starlette TestClient deprecation warning remains. Production build passed.
- AI and ML are deferred to the Major Project.

## Repeat verification

With FastAPI running, run the following from backend after the full import.

```powershell
.\.venv\Scripts\python.exe -m scripts.verify_archive
.\.venv\Scripts\python.exe -m scripts.verify_minor
.\.venv\Scripts\python.exe -m pytest -q
```

With the frontend running and Playwright installed under .local, run node scripts/atlas-browser.cjs and node scripts/live-chart.cjs from the project root. The archive check is read-only. Do not use the production database for isolated test writes.