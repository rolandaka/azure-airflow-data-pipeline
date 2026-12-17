from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text, DateTime
from sqlalchemy.engine import Engine

from src.config import Config, setup_logging

logger = setup_logging()


def get_engine() -> Engine:
    """Create SQL Database engine."""
    return create_engine(Config.DB_URL)


def raw_schema(engine: Engine) -> None:
    """Create a schema and a landing table if none exists."""
    ddl = """
    CREATE SCHEMA IF NOT EXISTS raw;

    CREATE TABLE IF NOT EXISTS raw.daily_weather (
        city_id INT NOT NULL,
        city_name VARCHAR(100) NOT NULL,
        latitude DOUBLE PRECISION,
        longitude DOUBLE PRECISION,
        weather_date DATE NOT NULL,
        temp_max_c DOUBLE PRECISION,
        temp_min_c DOUBLE PRECISION,
        precipitation_mm DOUBLE PRECISION,
        wind_speed_max_kmh DOUBLE PRECISION,
        ingested_at_utc TIMESTAMP WITH TIME ZONE,
        PRIMARY KEY (city_id, weather_date)
    );
    """

    with engine.begin() as conn:
        conn.execute(text(ddl))


def load_weather_to_postgres(parquet_path: Path, target_date: str) -> int:
    """Idempotently load a daily Parquet partition into raw.daily_weather."""
    if not parquet_path.exists():
        raise FileNotFoundError(f"Parquet file not found at {parquet_path}")

    logger.info(f"Reading Parquet file from {parquet_path}")
    df = pd.read_parquet(parquet_path)
    df["weather_date"] = pd.to_datetime(df["weather_date"]).dt.date

    engine = get_engine()
    raw_schema(engine)

    with engine.begin() as conn:
        delete_stmt = text("DELETE FROM raw.daily_weather WHERE weather_date = :dt")
        conn.execute(delete_stmt, {"dt": target_date})
        logger.info(
            f"Successfully cleared existing records for weather_date = {target_date}"
        )

        df.to_sql(
            name="daily_weather",
            con=conn,
            schema="raw",
            if_exists="append",
            index=False,
            method="multi",
            dtype={"ingested_at_utc": DateTime(timezone=True)}
        )

    logger.info(f"Successfully loaded {len(df)} rows to daily_weather")
    return len(df)
