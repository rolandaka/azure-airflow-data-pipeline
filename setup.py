import argparse
from datetime import UTC, datetime

from src.config import setup_logging
from src.extract import extract_weather
from src.load import load_weather_to_postgres

logger = setup_logging()


def run_pipeline(target_date: str) -> None:
    logger.info(f"===== Starting Weather Pipeline for {target_date} =====")
    parquet_path = extract_weather(target_date=target_date)
    rows_loaded = load_weather_to_postgres(
        parquet_path=parquet_path, target_date=target_date
    )
    logger.info(f"===== Pipeline Finished | Rows Loaded {rows_loaded} =====")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run daily weather ETL pipeline.")
    parser.add_argument(
        "--date",
        type=str,
        default=datetime.now(UTC).strftime("%Y-%m-%d"),
        help="Target date in YYYY-MM-DD format (defaults to today UTC).",
    )
    args = parser.parse_args()
    run_pipeline(target_date=args.date)
