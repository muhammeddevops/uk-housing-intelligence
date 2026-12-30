from unittest.mock import MagicMock, patch

import pandas as pd

from housing.storage.postgres import (
    get_connection,
    initialise_database,
    load_gold_data_to_postgres,
    load_housing_market_data,
    load_rental_affordability_data,
)


@patch("housing.storage.postgres.psycopg.connect")
def test_get_connection(mock_connect):
    mock_connection = MagicMock()
    mock_connect.return_value = mock_connection

    connection = get_connection()

    assert connection is mock_connection

    mock_connect.assert_called_once()


@patch("housing.storage.postgres.get_connection")
def test_initialise_database(mock_get_connection, tmp_path, monkeypatch):
    mock_connection = MagicMock()
    mock_get_connection.return_value = mock_connection

    sql_directory = tmp_path / "sql"
    sql_directory.mkdir()

    sql_file = sql_directory / "create_tables.sql"
    sql_file.write_text("CREATE TABLE example (id INTEGER);")

    staging_sql_file = sql_directory / "create_staging_tables.sql"
    staging_sql_file.write_text("CREATE SCHEMA staging;")

    monkeypatch.setattr(
        "housing.storage.postgres.PROJECT_ROOT",
        tmp_path
    )

    initialise_database()

    assert mock_connection.execute.call_count == 2

    mock_connection.close.assert_called_once()



@patch("housing.storage.postgres.get_connection")
@patch("housing.storage.postgres.pd.read_parquet")
def test_load_housing_market_data(mock_read_parquet, mock_get_connection):
    mock_df = pd.DataFrame(
        {
            "reference_date": [pd.Timestamp("2026-01-01")],
            "area_code": ["E12000002"],
            "area_name": ["North West"],
            "house_price_index": [120.5],
            "house_price_status": ["unmarked"],
            "rental_price_index": [130.2],
            "rental_price": [950.0],
            "rental_index_status": ["available"],
            "rental_price_status": ["available"],
            "monthly_rent_change": [None],
            "annual_rent_change": [2.5],
            "monthly_rent_change_status": ["unavailable"],
            "annual_rent_change_status": ["available"],
        }
    )

    mock_read_parquet.return_value = mock_df

    mock_connection = MagicMock()
    mock_get_connection.return_value = mock_connection

    mock_connection.__enter__.return_value = mock_connection

    mock_cursor = MagicMock()
    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor

    result = load_housing_market_data()

    assert result == 1
    mock_read_parquet.assert_called_once()

    mock_cursor.executemany.assert_called_once()
    mock_connection.__enter__.assert_called_once()

    insert_query = (
        mock_cursor.executemany.call_args.args[0]
    )

    assert "ON CONFLICT" in insert_query
    assert "DO UPDATE" in insert_query

    mock_connection.close.assert_called_once()


@patch("housing.storage.postgres.get_connection")
@patch("housing.storage.postgres.pd.read_parquet")
def test_load_rental_affordability_data(mock_read_parquet, mock_get_connection):
    mock_df = pd.DataFrame(
        {
            "area_code": ["E12000002", "E12000001"],
            "area_name": ["North West", "North East"],
            "rental_reference_date": [
                pd.Timestamp("2026-09-01"),
                pd.Timestamp("2026-09-01"),
            ],
            "median_weekly_earnings": [650.0, 620.0],
            "median_monthly_earnings": [2816.67, 2686.67],
            "monthly_rent": [950.0, 800.0],
            "annual_rent": [11400.0, 9600.0],
            "rent_to_earnings_ratio": [42.0, 35.5],
        }
    )

    mock_read_parquet.return_value = mock_df

    mock_connection = MagicMock()
    mock_get_connection.return_value = mock_connection
    mock_connection.__enter__.return_value = mock_connection

    mock_cursor = MagicMock()
    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor

    result = load_rental_affordability_data()

    assert result == 2
    mock_read_parquet.assert_called_once()

    mock_cursor.executemany.assert_called_once()

    insert_query = mock_cursor.executemany.call_args.args[0]

    assert "INSERT INTO rental_affordability" in insert_query
    assert "ON CONFLICT (area_code)" in insert_query
    assert "DO UPDATE" in insert_query

    mock_connection.close.assert_called_once()



def test_load_gold_data_to_postgres():
    # Arrange
    with (
        patch("housing.storage.postgres.load_housing_market_data") as mock_housing,
        patch("housing.storage.postgres.load_rental_affordability_data") as mock_rental,
    ):
        mock_housing.return_value = 2100
        mock_rental.return_value = 395

        # Act
        result = load_gold_data_to_postgres()


        # Assert
        assert result == (2100, 395)
        mock_housing.assert_called_once()
        mock_rental.assert_called_once()