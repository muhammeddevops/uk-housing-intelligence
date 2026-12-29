from unittest.mock import MagicMock, patch

import pandas as pd

from housing.storage.postgres import get_connection, initialise_database, load_housing_market_data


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

    monkeypatch.setattr(
        "housing.storage.postgres.PROJECT_ROOT",
        tmp_path
    )

    initialise_database()

    mock_connection.execute.assert_called_once_with(
        "CREATE TABLE example (id INTEGER);"
    )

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
    

    insert_query = (
        mock_cursor.executemany.call_args.args[0]
    )

    assert "ON CONFLICT" in insert_query
    assert "DO UPDATE" in insert_query

    mock_connection.close.assert_called_once()
