# System architecture

```mermaid
flowchart LR
 Archive[Open-Meteo archive] --> ETL[Python and Pandas]
 ETL --> Atlas[(MongoDB Atlas)]
 Atlas --> Repo[PyMongo repositories] --> API[FastAPI]
 Current[Open-Meteo forecast] --> API
 API --> React[React and Chart.js]
 React --> CSV[CSV or print]
```

## ETL

```mermaid
flowchart TD
 Sample[Seven-day smoke-test sample] --> Fetch[Download with two retries]
 Fetch --> CSV[Raw CSV and source metadata]
 CSV --> Clean[Validate timestamps, units and ranges]
 Clean --> Processed[Clean CSV]
 Clean --> Load[Transactional upserts in batches of 500]
 Load --> Check[Verify document counts and dates]
 Check -->|Sample verified| Years[Ten cities × yearly batches]
 Years --> Fetch
 Check --> Summary[Daily and monthly summaries and indicators]
```

Raw files are reproducible inputs only. The importer revalidates raw data before writing. Invalid timestamps and duplicates are discarded, retaining the last row for an hour. Out-of-range values become null. No interpolation is applied. See app/services/preprocessing.py for bounds. A failed transaction can be retried without discarding committed batches. Resume reuses raw files and repeats idempotent upserts. After interrupted downloads, remove the resume flag to obtain fresh files. Confirm current provider access, terms, and quotas before a bulk archive run.

## Read flow

```mermaid
sequenceDiagram
 participant R as React
 participant F as FastAPI
 participant A as Atlas
 R->>F: GET with typed city and IST dates
 F->>A: Check city and aggregate matching hours
 A-->>F: Grouped observations
 F-->>R: Weighted statistics or streamed CSV
```

Synchronous routes run in the thread pool. Each worker shares one TLS client. Startup probes Atlas and continues when unavailable. Shutdown releases the client. Current conditions use backend location constants even before city seeding. Observations are cached for five minutes and rejected at one hour of age. Historical requests have no dependency on current conditions.

## Access control

React restores the signed-in profile before mounting weather pages. FastAPI checks the session against the Atlas users collection before serving application routes. Current weather remains independent of historical measurements but requires account storage. See [authentication](authentication.md).
