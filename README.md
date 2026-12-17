# Azure Airflow Data Pipeline

Daily weather ETL: fetch city weather from the Open-Meteo API, write a Parquet file, and load it into PostgreSQL.

## Prerequisites

- Python 3.14 or newer (or Docker)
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

## Test and lint

Run the test suite (tests live in `tests/`):

```powershell
python -m pytest
```

Check code style with ruff:

```powershell
ruff check .
```

## Configure

Create a `.env` file in the project root. `src/config.py` loads it at startup.

```env
API_BASE_URL=https://open-meteo.com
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

## Run with Docker

You can also build and run the pipeline inside a Docker container using the provided `Dockerfile` (based on `python:3.11-slim`).

### Build the image

From the project root:

```powershell
docker build -t weather-pipeline:latest .
```

### Run the container

Run the pipeline for today (UTC) using your `.env` file:

```powershell
docker run --rm --env-file .env weather-pipeline:latest
```

> **Note:** If PostgreSQL is running locally on your host machine rather than in another container, set `DB_HOST=host.docker.internal` in your `.env` file (or pass `-e DB_HOST=host.docker.internal` to `docker run`).

To run for a specific date, override the default `CMD` (`python -m src.main`) with the `--date` flag:

```powershell
docker run --rm --env-file .env weather-pipeline:latest python -m src.main --date 2026-11-28
```

To persist the generated Parquet files (`data/raw`) and `app.log` to your host machine, mount a volume to `/app/data`:

```powershell
docker run --rm --env-file .env -v "\${PWD}/data:/app/data" weather-pipeline:latest
```
