# NimbusNexus AI

**National Weather Big Data Analytics Platform – South India Edition**

Weather & Climate Intelligence Platform · Beyond Weather. Into Intelligence.

Bhoomika Gupta · B.Tech Computer Science and Engineering · 2026–27  
Dr. Shakuntala Misra National Rehabilitation University, Lucknow  
Project guide Mr. Indra Nath Roy · Academic Minor Project · 1.0.0

The dashboard combines current weather for Bengaluru, Chennai and Hyderabad with an Atlas-backed historical analysis workflow. Compare cities, examine seasons and extremes, explore rolling averages, download filtered CSVs and print a summary. [Implementation status and measured coverage](docs/IMPLEMENTATION_STATUS.md) distinguish the validated local sample from Atlas records.

![Live weather in the three cities](docs/screenshots/1440-1.png)

## Minor Project quick start on another Windows laptop

Extract the ZIP or clone the supplied bundle with `git clone NimbusNexus-Minor.bundle NimbusNexus`. Open PowerShell in the resulting folder. Install Python 3.12 with the Python launcher, Node.js with npm and Git if cloning. Internet access is required for installation, current weather and Atlas.

To start with live weather only, run these commands. The setup script creates both local environment files without overwriting existing values.

```powershell
.\scripts\setup.ps1 -SkipAtlas
.\scripts\start.ps1
```

Open [Current Weather](http://localhost:5173/current) and switch between temperature, humidity, rainfall, wind speed and pressure. The chart requires matching observation timestamps. The historical pages show a connection notice until Atlas is available.

For a complete Minor Project demonstration, configure Atlas as described below. The minor script imports the bundled Open-Meteo samples, regenerates summaries and verifies the API, including comparison, pagination and CSV counts. Select **2016-01-01 through 2016-01-07** on Historical Analysis or City Comparison. Use Reports to export the same range. The optional 10-year import is separate. AI and ML are reserved for the Major Project.

## Windows setup with Atlas

Use Python 3.12 with the Windows launcher, Node.js and npm. This workspace was tested with Python 3.12 and Node 26. From the project root, copy backend/.env.example to backend/.env if it does not exist. Follow [Atlas setup](docs/database.md) to grant database-scoped permissions, allow your public IP and set MONGODB_URI privately. Never place it in a Vite variable. Keep MONGODB_DB_NAME set to nimbusnexus_db. The frontend template points to FastAPI on 127.0.0.1 port 8000.

```powershell
.\scripts\setup.ps1
.\scripts\minor.ps1
.\scripts\start.ps1
.\scripts\test.ps1
```

Use [dashboard](http://localhost:5173), [API](http://127.0.0.1:8000/health), [Atlas ping](http://127.0.0.1:8000/health/db) and [Swagger](http://127.0.0.1:8000/docs). Restart the API after editing its environment. When Atlas is unavailable, setup stops at initialization. The current weather view can still run with installed dependencies.

```powershell
.\scripts\import-data.ps1 -Full -Resume
.\scripts\test.ps1 -Browser
```

The full command first verifies a sample, then processes city-year batches. Optional filters include -City Chennai -Start 2024-01-01 -End 2024-12-31. Check provider quotas before a full run. Use the validation output to document actual coverage.

## Manual fallback

Run from the project root if PowerShell blocks scripts. Keep existing .env files. In backend configure Atlas as above.

```powershell
npm.cmd ci --prefix frontend
Set-Location backend
py -3.12 -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.lock
& $py -m scripts.init_database
& $py -m scripts.collect_data --sample --resume
& $py -m scripts.import_data --sample
& $py -m scripts.validate_data --sample
& $py -m scripts.generate_summaries
& $py -m pytest
& $py -m uvicorn app.main:app --port 8000
```

For the full archive repeat collection, import and validation without --sample, followed by summary generation. In a second terminal at the root run npm.cmd run dev --prefix frontend. Use npm.cmd run build --prefix frontend for production assets.

## Project map

- frontend/src contains React Router navigation, Axios hooks, Chart.js views, theme styles and eight pages.
- backend/app contains FastAPI, Pydantic, PyMongo repositories, validators and NumPy analytics.
- backend/scripts contains initialization and Pandas ETL. backend/tests contains pytest and HTTPX tests.
- data/raw and data/processed hold local backups. data/exports is available for saved reports. Generated data is ignored by Git.
- scripts contains Windows helpers and Chrome checks. docs contains diagrams, screenshots and verification notes.

Read the [academic scope](docs/blueprint.md), [architecture and ETL](docs/architecture.md), [collections](docs/database.md), [API and statistical methods](docs/api.md) and [testing guide](docs/testing.md).

Weather data by [Open-Meteo](https://open-meteo.com/) via the [historical archive](https://open-meteo.com/en/docs/historical-weather-api) and [forecast service](https://open-meteo.com/en/docs). Gridded estimates may differ from local observations. Incomplete rainfall is flagged. Indicators are for academic analysis only. No model or assistant is deployed.