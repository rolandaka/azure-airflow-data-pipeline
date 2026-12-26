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

You can also build and run the pipeline inside a Docker container using the provided `Dockerfile` (based on `python:3.11-slim`). The image entrypoint is `python -m src.setup`, which runs the pipeline for today (UTC) by default.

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

To run for a specific date, pass `--date` to the entrypoint:

```powershell
docker run --rm --env-file .env weather-pipeline:latest --date 2026-11-28
```

To persist the generated Parquet files (`data/raw`) to your host machine, mount a volume to `/app/data`:

```powershell
docker run --rm --env-file .env -v "${PWD}/data:/app/data" weather-pipeline:latest
```

### Docker Compose

`docker-compose.yml` defines two services: `postgres` (PostgreSQL 16) and `pipeline`. Compose builds the same `Dockerfile`, points the pipeline at `DB_HOST=postgres`, waits for Postgres to become healthy, and mounts `./data` to `/app/data` so Parquet files are written to the host. The pipeline runs once and exits; Postgres stays running until you tear it down.

Prerequisites: Docker with Compose v2 (`docker compose version`) and a `.env` file in the project root (see [Configure](#configure)). Compose uses `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` for the database (defaults: `de_user`, `de_password`, `weather_dw`) and overrides the pipeline's `DB_*` connection values, so you can leave the `DB_*` entries in `.env` unchanged. To customize the database, set the `POSTGRES_*` variables in your shell or `.env` before running Compose.

1. Build the image and start Postgres:

```powershell
docker compose build
docker compose up -d postgres
docker compose ps
```

2. Run the pipeline for today (UTC):

```powershell
docker compose run --rm pipeline
```

Run for a specific date:

```powershell
docker compose run --rm pipeline --date 2026-11-28
```

Parquet files appear under `data/raw/date=<YYYY-MM-DD>/` on the host. `app.log` is written inside the container only, so rely on the console output for logs. To follow Postgres logs:

```powershell
docker compose logs -f postgres
```

Teardown:

```powershell
docker compose down
```

This stops and removes the containers and network, but keeps the `postgres_data` volume and `./data`. To also delete the database volume and all Postgres data:

```powershell
docker compose down -v
```

To remove locally built images as well:

```powershell
docker compose down --rmi local
```
