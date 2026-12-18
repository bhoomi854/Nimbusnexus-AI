# Current audit · 18 December 2026

The live Atlas database was checked read-only. `/health` and `/health/db` both returned 200, but the prior status snapshot below does not match the current database contents.

|Collection / source|Current measured state|
|---|---|
|Seeded cities|10 documents (IDs 1–10); database configuration matches all ten city records.|
|weather_records|42,400 documents: Bengaluru 42,064; Chennai 168; Hyderabad 168; the seven new cities 0.|
|daily_summary / monthly_summary / unusual_weather|21 / 3 / 7 documents.|
|Bengaluru bounds|2016-01-01 00:00 through 2020-10-18 15:00 IST.|
|Chennai and Hyderabad bounds|2016-01-01 00:00 through 2016-01-07 23:00 IST.|
|Local raw / processed CSVs|33 / 33 files, covering the three original cities only. All 263,520 raw-file rows matched their per-file expected timestamps with no null measurements or rejected rows; this includes 504 seven-day sample rows that overlap the annual files (263,016 unique hours).|
|Active import process|None observed during the audit. No import was started.|

The additive `scripts.seed_cities` workflow updated the existing Atlas validators and seeded the ten city documents; the weather record count remained 42,400. Read-only API checks returned ten cities and ten comparison rows; the three existing sample cities returned 168 hours each and the seven added cities correctly returned zero. December grouped as Winter, and a city 10 history query returned zero records rather than fabricated data.

Weather collection size at inspection: 6,868,800 logical bytes, 3,657,728 storage bytes and 5,607,424 index bytes. Linear extrapolation to 876,720 weather records suggests roughly 190 MB combined collection storage and indexes; this is only an estimate. Atlas does not expose the cluster tier's storage limit through the configured database connection, so confirm remaining Atlas capacity in the Atlas console before importing.

Open-Meteo's current public terms state limits of 10,000 calls/day, 5,000/hour and 600/minute. Its current pricing page also marks Historical Archive access as requiring a Professional plan or higher. Account entitlement and billable request count were not confirmed. Do not start the expanded archive import or purchase a plan until access, quota and storage have been explicitly confirmed.

The backend suite passed 23 tests; two Atlas-gated tests were skipped. The Vite production build passed. Existing authentication unit tests ran; the Atlas account integration test was skipped.

The earlier verification below is historical and is not evidence of current Atlas coverage.

## Previous Atlas verification · 16 December 2026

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
- Pytest passed all 24 tests with RUN_ATLAS_TESTS enabled. The previously skipped test passed using nimbusnexus_test. A Starlette TestClient deprecation warning remains. Production build passed.
- AI and ML are deferred to the Major Project.

## Authenticated application

Registration, duplicate email rejection, validation, cookie attributes, CSRF checks, throttling, profile, refresh, sign-in, sign-out and expiry passed local tests. All eight pages and the CSV check passed in Chrome. The production HTTPS deployment has not been tested. Authentication requires Atlas. No weather data was reimported during this upgrade.

## Repeat verification

With FastAPI running, run the following from backend after the full import.

```powershell
.\.venv\Scripts\python.exe -m scripts.verify_archive
.\.venv\Scripts\python.exe -m scripts.verify_minor
$env:RUN_ATLAS_TESTS = '1'
.\.venv\Scripts\python.exe -m pytest -q
```

With the frontend running and Playwright installed under .local, run node scripts/atlas-browser.cjs and node scripts/live-chart.cjs from the project root. The archive check reads the weather collections and creates and removes a temporary QA account. Do not use the production database for isolated test writes.