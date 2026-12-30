from unittest.mock import MagicMock

import pandas as pd

from housing.storage import staging


def test_load_hpi_to_staging(monkeypatch, tmp_path):
    # Arrange
    hpi_dir = tmp_path / "uk_hpi"
    hpi_dir.mkdir()
    
    df = pd.DataFrame(
        {
            "reference_date": [
                pd.Timestamp("2026-08-01"),
                pd.Timestamp("2026-07-01"),
            ],
            "area_code": ["E92000001", "E12000001"],
            "area_name": ["England", "North East"],
            "price_index": [125.5, None],
            "observation_status": ["p", None],
        }
    )
    

    source_path = hpi_dir / "uk_hpi_indices.parquet"
    df.to_parquet(source_path)

    monkeypatch.setattr(staging, "SILVER_DATA_DIR", tmp_path)

    mock_connection = MagicMock()
    mock_cursor = mock_connection.cursor.return_value.__enter__.return_value
    mock_copy = mock_cursor.copy.return_value.__enter__.return_value

    monkeypatch.setattr(
        staging,
        "get_connection",
        lambda: mock_connection,
    )

    # Act
    result = staging.load_hpi_to_staging()

    # Assert
    assert result == 2

    mock_cursor.execute.assert_called_once_with(
        "TRUNCATE TABLE staging.stg_uk_hpi"
    )

    assert mock_copy.write_row.call_count == 2

    second_record = mock_copy.write_row.call_args_list[1].args[0]
    assert second_record[3] is None
    assert second_record[4] is None

    mock_connection.close.assert_called_once()


def test_load_pipr_to_staging(monkeypatch, tmp_path):
    # Arrange
    pipr_dir = tmp_path / "pipr"
    pipr_dir.mkdir()

    df = pd.DataFrame(
        {
            "reference_date": [pd.Timestamp("2026-09-01")],
            "area_code": ["E92000001"],
            "area_name": ["England"],
            "region_or_country_name": ["England"],
            "property_category": ["overall"],
            "index_status": ["ok"],
            "index": [125.5],
            "monthly_change_status": ["ok"],
            "monthly_change": [0.5],
            "annual_change_status": ["ok"],
            "annual_change": [4.2],
            "rental_price_status": ["ok"],
            "rental_price": [1300.0],
        }
    )

    source_path = pipr_dir / "pipr_data.parquet"
    df.to_parquet(source_path)

    monkeypatch.setattr(staging, "SILVER_DATA_DIR", tmp_path)

    mock_connection = MagicMock()
    mock_cursor = mock_connection.cursor.return_value.__enter__.return_value
    mock_copy = mock_cursor.copy.return_value.__enter__.return_value

    monkeypatch.setattr(staging, "get_connection", lambda: mock_connection)

    # Act
    result = staging.load_pipr_to_staging()


    # Assert
    assert result == 1

    mock_cursor.execute.assert_called_once_with(
        "TRUNCATE TABLE staging.stg_pipr"
    )

    mock_copy.write_row.assert_called_once()

    record = mock_copy.write_row.call_args.args[0]
    assert record[1] == "E92000001"
    assert record[4] == "overall"
    assert record[12] == 1300.0

    mock_connection.close.assert_called_once()



def test_load_ashe_to_staging(monkeypatch, tmp_path):
    # Arrange
    ashe_dir = tmp_path / "ashe"
    ashe_dir.mkdir()

    df = pd.DataFrame(
                {
            "area_name": ["England"],
            "area_code": ["E92000001"],
            "median_earnings": [728.5],
            "median_cv": [1.2],
            "median_status": ["precise"],
            "mean_earnings": [850.2],
            "mean_cv": [1.5],
            "mean_status": ["precise"],
        }
    )

    source_path = ashe_dir / "ashe_earnings.parquet"
    df.to_parquet(source_path)

    monkeypatch.setattr(staging, "SILVER_DATA_DIR", tmp_path)

    mock_connection = MagicMock()
    mock_cursor = mock_connection.cursor.return_value.__enter__.return_value
    mock_copy = mock_cursor.copy.return_value.__enter__.return_value

    monkeypatch.setattr(staging, "get_connection", lambda: mock_connection)

    # Act
    result = staging.load_ashe_to_staging()

    # Assert
    assert result == 1

    mock_cursor.execute.assert_called_once_with(
        "TRUNCATE TABLE staging.stg_ashe"
    )

    mock_copy.write_row.assert_called_once()

    record = mock_copy.write_row.call_args.args[0]
    assert record[0] == "England"    
    assert record[1] == "E92000001"
    assert record[2] == 728.5
    assert record[7] == "precise"

    mock_connection.close.assert_called_once()
