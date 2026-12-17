from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from src.load import load_weather_to_postgres


@pytest.fixture
def sample_parquet_file(tmp_path: Path) -> Path:
    """Create temporary Parquet file to immitate extracted weather data"""
    df = pd.DataFrame(
        [
            {
                "city_id": 1,
                "city_name": "Phnom Penh",
                "latitude": 11.5564,
                "longitude": 104.9282,
                "weather_date": "2026-12-02",
                "temp_max_c": 31.8,
                "temp_min_c": 23.5,
                "precipitation_mm": 0.0,
                "wind_speed_max_kmh": 12.4,
                "ingested_at_utc": "2026-12-02T00:00:00+00:00",
            }
        ]
    )

    patition_dir = tmp_path / "date=2026-12-02"
    patition_dir.mkdir(parents=True)
    file_path = patition_dir / "weather.parquet"
    df.to_parquet(file_path, index=False)
    return file_path


def test_load_raises_when_parquet_missing(tmp_path: Path):
    """Verify FileNotFound is raised if source Parquet file does not exist"""
    missing_path = tmp_path / "date=2026-12-02" / "does_not_exist.parquet"

    with pytest.raises(FileNotFoundError, match="Parquet file not found"):
        load_weather_to_postgres(parquet_path=missing_path, target_date="2026-12-02")


@patch("src.load.get_engine")
@patch("pandas.DataFrame.to_sql")
def test_load_weather_indempodent_execution(
    mock_to_sql: MagicMock, mock_get_engine: MagicMock, sample_parquet_file: Path
):
    """Verify DDL, DELETE for target_date, and DataFrame.to_sql execute cleanly."""
    mock_engine = MagicMock()
    mock_conn = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = mock_conn
    mock_get_engine.return_value = mock_engine

    rows_loaded = load_weather_to_postgres(
        parquet_path=sample_parquet_file, target_date="2026-12-02"
    )

    assert rows_loaded == 1
    # Verify two SQL statements executed via conn.execute (1: DDL setup, 2: DELETE target_date)
    assert mock_conn.execute.call_count == 2

    # Verify the second execute call passed the expected target_date parameter
    delete_call_args = mock_conn.execute.call_args_list[1]
    assert delete_call_args[0][1] == {"dt": "2026-12-02"}

    # Verify DataFrame.to_sql was called once with expected table and schema
    mock_to_sql.assert_called_once()
    _, kwargs = mock_to_sql.call_args
    assert kwargs["name"] == "daily_weather"
    assert kwargs["schema"] == "raw"
    assert kwargs["if_exists"] == "append"
