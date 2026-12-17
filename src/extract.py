from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src.config import Config, setup_logging

logger = setup_logging()


def create_session() -> requests.Session:
    session = requests.Session()
    retries = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )

    adapter = HTTPAdapter(max_retries=retries)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def fetch_city_weather(session: requests.Session, city: dict, target_date: str) -> dict:
    try:
        params = {
            "latitude": city["lat"],
            "longitude": city["long"],
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
            "timezone": "UTC",
            "start_date": target_date,
            "end_date": target_date,
        }

        response = session.get(Config.api_url, params=params, timeout=10)
        response.raise_for_status()
        payload = response.json()

        daily = payload.get("daily")
        if not isinstance(daily, dict):
            raise TypeError("Expected 'daily' payload to be a dictionary")

        return {
            "city_id": city["city_id"],
            "city_name": city["name"],
            "latitude": float(city["lat"]),
            "longitude": float(city["long"]),
            "weather_date": target_date,
            "temp_max_c": daily["temperature_2m_max"][0],
            "temp_min_c": daily["temperature_2m_min"][0],
            "precipitation_mm": daily["precipitation_sum"][0],
            "wind_speed_max_kmh": daily["wind_speed_10m_max"][0],
            "ingested_at_utc": datetime.now(UTC).isoformat(),
        }
    except (KeyError, AttributeError, ValueError, IndexError, TypeError) as exc:
        city_name = (
            city.get("name", "Unknown")
            if isinstance(city, dict)
            else "Invalid city object"
        )
        raise ValueError(
            f"Malformed data or schema error for city '{city_name}': {exc}"
        ) from exc


def extract_weather(target_date: str) -> Path:
    logger.info(f"Start extraction for date: {target_date}")
    session = create_session()
    records = []

    for city in Config.CITIES:
        city_name = (
            city.get("name", "Unknown") if isinstance(city, dict) else "Invalid city"
        )
        try:
            record = fetch_city_weather(session, city, target_date)
            records.append(record)
            logger.info(f"Fetched data for {city_name}")
        except requests.RequestException as exc:
            logger.error(f"Network/HTTP error fetching data for {city_name}: {exc}")
            raise
        except (KeyError, AttributeError, ValueError) as exc:
            logger.error(f"Data parsing/validation error for {city_name}: {exc}")
            raise

    df = pd.DataFrame(records)
    output_dir = Config.data_dir / f"date={target_date}"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "weather.parquet"

    df.to_parquet(output_path, index=False)
    logger.info(f"Saved {len(df)} records to {output_path}")
    return output_path


if __name__ == "__main__":
    today_utc = datetime.now(UTC).strftime("%Y-%m-%d")
    extract_weather(target_date=today_utc)
