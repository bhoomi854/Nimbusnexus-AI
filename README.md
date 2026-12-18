# NimbusNexus AI

**National Weather Big Data Analytics Platform – South India Edition**

Weather & Climate Intelligence Platform · Beyond Weather. Into Intelligence.

Bhoomika Gupta · B.Tech Computer Science and Engineering · 2026–27  
Dr. Shakuntala Misra National Rehabilitation University, Lucknow  
Project guide Mr. Indra Nath Roy · Academic Minor Project · 1.0.0

The dashboard combines current weather for ten South Indian cities with an Atlas-backed historical analysis workflow. Compare cities, examine seasons and extremes, explore rolling averages, download filtered CSVs and print a summary. Complete 2016–2025 coverage would contain 876,720 hourly records; [implementation status and measured coverage](docs/IMPLEMENTATION_STATUS.md) report what is actually present in Atlas and local files.

![NimbusNexus weather dashboard](docs/screenshots/1440-1.png)

## Windows setup with authentication

Extract the authenticated ZIP. Install Python 3.12 with the Windows launcher, Node.js with npm and Git if cloning. Open PowerShell in the extracted project folder. The frontend and API run as separate services.

1. If backend/.env is absent, copy backend/.env.example to backend/.env. Follow [Atlas configuration](docs/database.md) to allow your current IP and enter MONGODB_URI privately. Keep MONGODB_DB_NAME set to nimbusnexus_db. Leave AUTH_SECRET blank on first setup for automatic generation.
2. Run the following commands. Setup installs locked dependencies, initializes the collection definitions and indexes, seeds the city configuration and prepares the users collection. There is no weather import during setup.

```powershell
.\scripts\setup.ps1
.\scripts\start.ps1
.\scripts\test.ps1
```

3. Open [Sign up](http://localhost:5173/signup). Register a personal account, then use [Login](http://localhost:5173/login). Open the user icon to view your profile or sign out. All eight application pages, including reports, require login. Use localhost consistently. Vite forwards /api and /health to FastAPI at 127.0.0.1 port 8000.
4. For a configured installation simply run scripts/start.ps1. Use [health](http://127.0.0.1:8000/health), [database ping](http://127.0.0.1:8000/health/db) and [Swagger](http://127.0.0.1:8000/docs). Restart FastAPI after environment changes. The -SkipAtlas setup option prepares dependencies and the local key only. Authentication needs Atlas.

If PowerShell restricts local scripts, use the following manual commands after setting up backend/.env.

```powershell
npm.cmd ci --prefix frontend
Set-Location backend
py -3.12 -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.lock
& $py -m scripts.prepare_auth
& $py -m scripts.init_database
& $py -m scripts.init_auth
& $py -m uvicorn app.main:app --port 8000
```

In another terminal at the project root run npm.cmd run dev --prefix frontend. For an existing Atlas database, run `.\.venv\Scripts\python.exe -m scripts.seed_cities` from `backend` to safely update the city validator and upsert the ten city documents; it does not delete weather records. Restart FastAPI after code changes. For an existing populated database, do not rerun imports. A full historical import is a large operation: confirm Atlas capacity and Open-Meteo Archive access/terms first, and do not run scripts/import-data.ps1 -Full -Resume without that review.

Read the [authentication and HTTPS deployment guide](docs/authentication.md) and [test instructions](docs/testing.md). No account or private environment file is distributed. The archive includes sanitized .env.example templates.

## Project map

- frontend/src contains React Router navigation, Axios hooks, Chart.js views, theme styles and eight pages.
- backend/app contains FastAPI, Pydantic, PyMongo repositories, validators and NumPy analytics.
- backend/scripts contains initialization and Pandas ETL. backend/tests contains pytest and HTTPX tests.
- data/raw and data/processed hold local backups. data/exports is available for saved reports. Generated data is ignored by Git.
- scripts contains Windows helpers and Chrome checks. docs contains diagrams, screenshots and verification notes.

Read the [academic scope](docs/blueprint.md), [architecture and ETL](docs/architecture.md), [collections](docs/database.md), [API and statistical methods](docs/api.md) and [testing guide](docs/testing.md).

Weather data by [Open-Meteo](https://open-meteo.com/) via the [historical archive](https://open-meteo.com/en/docs/historical-weather-api) and [forecast service](https://open-meteo.com/en/docs). Gridded estimates may differ from local observations. Incomplete rainfall is flagged. Indicators are for academic analysis only. No model or assistant is deployed.