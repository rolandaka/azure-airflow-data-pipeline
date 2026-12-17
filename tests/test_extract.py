import pandas as pd
import pytest
import requests

from src.config import Config
from src.extract import create_session, extract_weather, fetch_city_weather


@pytest.fixture
def sample_api_response() -> dict:
    return {
        "latitude": 11.5567,
        "longitude": 104.9282,
        "daily": {
            "time": ["2026-12-01"],
            "temperature_2m_max": [32.5],
            "temperature_2m_min": [24.1],
            "precipitation_sum": [1.2],
            "wind_speed_10m_max": [14.8],
        },
    }


def test_fetch_city_weather_success(requests_mock, sample_api_response):
    """Verify API JSON payload is parsed into the expected flat directory"""
    requests_mock.get(Config.api_url, json=sample_api_response, status_code=200)
    session = create_session()
    city = {"city_id": 1, "name": "Phnom Penh", "lat": 11.5564, "long": 104.9282}

    results = fetch_city_weather(session, city, target_date="2026-12-01")

    assert results["city_id"] == 1
    assert results["city_name"] == "Phnom Penh"
    assert results["temp_max_c"] == 32.5
    assert results["temp_min_c"] == 24.1
    assert results["precipitation_mm"] == 1.2
    assert results["wind_speed_max_kmh"] == 14.8
    assert results["weather_date"] == "2026-12-01"


def test_extract_weather_creates_parquet(
    requests_mock, sample_api_response, tmp_path, monkeypatch
):
    """Verify full extraction writes a valid partitioned Parquet file."""
    monkeypatch.setattr(Config, "data_dir", tmp_path)
    monkeypatch.setattr(
        Config,
        "CITIES",
        [{"city_id": 1, "name": "Phnom Penh", "lat": 11.5564, "long": 104.9282}],
    )

    requests_mock.get(Config.api_url, json=sample_api_response, status_code=200)

    output_path = extract_weather(target_date="2026-12-01")

    assert output_path.exists()
    assert output_path == tmp_path / "date=2026-12-01" / "weather.parquet"

    df = pd.read_parquet(output_path)
    assert len(df) == 1
    assert df.loc[0, "city_name"] == "Phnom Penh"


def test_fetch_city_weather_raises_on_http_error(requests_mock):
    """Verify HTTP 500 errors raise RequestException"""
    requests_mock.get(Config.api_url, status_code=500)
    session = create_session()
    city = {"city": 1, "name": "Phnom Penh", "lat": 11.5564, "long": 104.9282}

    with pytest.raises(requests.exceptions.RequestException):
        fetch_city_weather(session, city, target_date="2026-12-01")
