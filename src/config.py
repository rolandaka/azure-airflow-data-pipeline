import logging
import os
from pathlib import Path

from dotenv import load_dotenv

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_PROJECT_ROOT / ".env")


def setup_logging() -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(_PROJECT_ROOT / "app.log"),
        ],
    )
    return logging.getLogger("weather_pipeline")


class Config:
    data_dir: Path = _PROJECT_ROOT / os.getenv("DATA_DIR", "data/raw")
    api_url: str | None = os.getenv("API_BASE_URL")

    CITIES: list[dict] = [
        {"city_id": 1, "name": "Phnom Penh", "lat": 11.5564, "long": 104.9282},
        {"city_id": 2, "name": "Singapore", "lat": 1.3521, "long": 103.8198},
        {"city_id": 3, "name": "Tokyo", "lat": 35.6762, "long": 139.6503},
        {"city_id": 4, "name": "London", "lat": 51.5072, "long": -0.1276},
    ]

    DB_URL: str = (
        f"postgresql://{os.getenv('DB_USER')}:"
        f"{os.getenv('DB_PASSWORD')}@"
        f"{os.getenv('DB_HOST')}:"
        f"{os.getenv('DB_PORT')}/"
        f"{os.getenv('DB_NAME')}"
    )
