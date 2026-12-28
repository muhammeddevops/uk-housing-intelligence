import pandas as pd
import pytest

from housing.validation.rental_affordability import (
    validate_rental_affordability_data,
)


@pytest.fixture
def valid_affordability_data():
    return pd.DataFrame(
        {
            "area_code": ["E12000001", "E12000002"],
            "area_name": ["North East", "North West"],
            "rental_reference_date": pd.to_datetime(
                ["2026-09-01", "2026-09-01"]
            ),
            "median_weekly_earnings": [600, 650],
            "median_monthly_earnings": [2600, 2816.67],
            "monthly_rent": [700, 750],
            "annual_rent": [8400, 9000],
            "rent_to_earnings_ratio": [26.92, 26.63],
        }
    )


def test_validate_rental_affordability_data(valid_affordability_data):
    validate_rental_affordability_data(valid_affordability_data)


def test_validate_rental_affordability_data_rejects_missing_columns(valid_affordability_data):
    invalid_df = valid_affordability_data.drop(columns=["monthly_rent"])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_rental_affordability_data(invalid_df)


def test_validate_rental_affordability_data_rejects_empty_dataframe(valid_affordability_data):
    invalid_df = valid_affordability_data.iloc[0:0]

    with pytest.raises(ValueError, match="dataset is empty"):
        validate_rental_affordability_data(invalid_df)


def test_validate_rental_affordability_data_rejects_missing_keys(valid_affordability_data):
    invalid_df = valid_affordability_data.copy()
    invalid_df.loc[0, "area_code"] = None

    with pytest.raises(ValueError, match="missing key fields"):
        validate_rental_affordability_data(invalid_df)


def test_validate_rental_affordability_data_rejects_duplicate_areas(valid_affordability_data):
    invalid_df = pd.concat(
        [valid_affordability_data, valid_affordability_data.iloc[[0]]],
        ignore_index=True
    )

    with pytest.raises(ValueError, match="Duplicate geographical areas"):
        validate_rental_affordability_data(invalid_df)



def test_validate_rental_affordability_data_rejects_non_positive_earnings(valid_affordability_data):
    invalid_df = valid_affordability_data.copy()
    invalid_df.loc[0, "median_weekly_earnings"] = 0

    with pytest.raises(ValueError, match="earnings must be positive"):
        validate_rental_affordability_data(invalid_df)



def test_validate_rental_affordability_data_rejects_negative_rent(valid_affordability_data):
    invalid_df = valid_affordability_data.copy()
    invalid_df.loc[0, "monthly_rent"] = -100

    with pytest.raises(ValueError, match="Monthly rent cannot be negative"):
        validate_rental_affordability_data(invalid_df)


def test_validate_rental_affordability_data_rejects_negative_ratio(valid_affordability_data):
    invalid_df = valid_affordability_data.copy()
    invalid_df.loc[0, "rent_to_earnings_ratio"] = -5

    with pytest.raises(ValueError, match="ratio cannot be negative"):
        validate_rental_affordability_data(invalid_df)


