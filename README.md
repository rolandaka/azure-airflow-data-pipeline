# Azure Airflow Data Pipeline

Daily weather ETL: fetch city weather from the Open-Meteo API, write a Parquet file, and load it into PostgreSQL.

## Prerequisites

- Python 3.14 or newer
- A reachable PostgreSQL database

## Install

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

`pip install -e .` installs runtime dependencies only. The `[dev]` extra also installs pytest, requests-mock, and ruff.

On macOS or Linux, activate the virtual environment with `source .venv/bin/activate`.

## Configure

Create a `.env` file in the project root. `src/config.py` loads it at startup.

```env
API_BASE_URL=https://api.open-meteo.com/v1/forecast
DATA_DIR=data/raw

DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
DB_NAME=weather
```

| Variable | Required | Purpose |
| --- | --- | --- |
| `API_BASE_URL` | Yes | Weather API base URL. The client sends Open-Meteo daily query parameters. |
| `DATA_DIR` | No | Parquet output directory. Defaults to `data/raw`. |
| `DB_USER` | Yes | PostgreSQL user |
| `DB_PASSWORD` | Yes | PostgreSQL password |
| `DB_HOST` | Yes | PostgreSQL host |
| `DB_PORT` | Yes | PostgreSQL port |
| `DB_NAME` | Yes | PostgreSQL database name |

The database must already exist. The load step creates the `raw` schema and `raw.daily_weather` table if they are missing.

## Run

Run the extract and load for today (UTC):

```powershell
python setup.py
```

Run for a specific date:

```powershell
python setup.py --date 2026-11-28
```

`--date` must be `YYYY-MM-DD`. The pipeline writes `data/raw/date=<YYYY-MM-DD>/weather.parquet`, replaces any existing rows for that date in `raw.daily_weather`, and appends the new rows. Logs go to the console and to `app.log`.
