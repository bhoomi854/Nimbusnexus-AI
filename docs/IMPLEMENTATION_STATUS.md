# Minor Project status · 16 December 2026

|State|Evidence|
|---|---|
|Verified|FastAPI and Vite started, Swagger exposed all core routes, current Open-Meteo data returned for all three cities. Chrome rendered all five live chart metrics and visited eight routes at 375, 768, 1024 and 1440 pixels. Theme and city changes and date validation exercised.|
|Verified|Vite production build passed. Pytest passed 16 tests and skipped 2 Atlas checks. One warning about future HTTPX TestClient compatibility. Real sample fixtures verified comparison and daily CSV values via TestClient with the repository boundary isolated.|
|Completed|React pages, ETL, five Atlas collection definitions, schema validators, indexes, seed scripts, bulk writes, IST statistics, filters, CSV reports, print layout, Windows helpers and setup guide.|
|Blocked|Atlas configuration unavailable. /health/db returned 503. Initialization and sample import stopped before any database writes. Actual indexes, seeding, queries, aggregation windows and database-backed downloads remain unverified.|
|Pending|Run scripts/minor.ps1 with an authorized Atlas user. The full 2016–2025 run follows sample verification. AI and ML are deferred to the Major Project.|
|Resolved|Fixed JSX syntax and PowerShell argument handling, redirected server output and split the chart bundle. Standalone pip was blocked so setup uses python -m pip.|

## Actual sample coverage

|City|Local hours|Dates IST|Imported in this run|
|---|---:|---|---:|
|Bengaluru|168|1–7 January 2016|0|
|Chennai|168|1–7 January 2016|0|
|Hyderabad|168|1–7 January 2016|0|

All 504 rows passed validation without missing hours, rejected rows or null measurements. Existing Atlas counts are unknown. The theoretical ten-year total is 263,016. The bundled samples are source inputs only. Production history comes exclusively from Atlas.
