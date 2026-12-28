import pandas as pd
import pytest


from housing.validation.housing_market import validate_housing_market_data


@pytest.fixture
def valid_housing_market_df():
    return pd.DataFrame(
        {
            "reference_date": pd.to_datetime(
                ["2025-01-01", "2025-02-01"]
            ),
            "area_code": ["E92000001", "E92000001"],
            "area_name": ["England", "England"],
            "house_price_index": [125.0, 126.0],
            "house_price_status": ["available","available"],
            "rental_price_index": [110.0, 111.0],
            "rental_price": [900.0, 905.0],
            "rental_index_status": ["available", "available"],
            "rental_price_status": ["available", "available"],
            "monthly_rent_change": [0.5, 0.6],
            "annual_rent_change": [4.0, 4.2],
            "monthly_rent_change_status": ["available", "available"],
            "annual_rent_change_status": ["available", "available"],
        }
    )


def test_validate_housing_market_data_accepts_valid_data(valid_housing_market_df):
    validate_housing_market_data(valid_housing_market_df)


def test_validate_housing_market_data_rejects_missing_columns(valid_housing_market_df):
    df = valid_housing_market_df.drop(columns=["area_code"])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_housing_market_data(df)


def test_validate_housing_market_data_rejects_missing_key_fields(valid_housing_market_df):
    df = pd.concat(
        [valid_housing_market_df, valid_housing_market_df.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(
        ValueError,
        match="Duplicate geography and reference date",
    ):
        validate_housing_market_data(df)