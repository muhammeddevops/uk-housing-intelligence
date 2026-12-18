import pandas as pd
import pytest

from housing.validation.pipr import validate_pipr_data


@pytest.fixture
def valid_pipr_data():
    """Create a valid transformed PIPR dataset."""

    return pd.DataFrame({
        "reference_date": [pd.Timestamp("2026-01-01")],
        "area_code": ["E07000244"],
        "area_name": ["Preston"],
        "region_or_country_name": ["North West"],
        "property_category": ["overall"],
        "index_status": ["available"],
        "index": [105.4],
        "monthly_change_status": ["available"],
        "monthly_change": [0.5],
        "annual_change_status": ["available"],
        "annual_change": [3.2],
        "rental_price_status": ["available"],
        "rental_price": [950.0],       
    })


def test_validate_pipr_data_accepts_valid_data(valid_pipr_data):
    validate_pipr_data(valid_pipr_data)


def test_validate_pipr_data_missing_columns(valid_pipr_data):
    invalid_df = valid_pipr_data.drop(columns=["index"])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_pipr_data(invalid_df)


def test_validate_pipr_data_empty_dataset(valid_pipr_data):

    empty_df = valid_pipr_data.iloc[0:0]

    with pytest.raises(ValueError, match="PIPR dataset is empty"):
        validate_pipr_data(empty_df)


def test_validate_pipr_data_missing_geography(valid_pipr_data):
    invalid_df = valid_pipr_data.copy()
    invalid_df.loc[0, "area_name"] = None

    with pytest.raises(ValueError, match="missing dates or area names"):
        validate_pipr_data(invalid_df)


def test_validate_pipr_data_duplicates(valid_pipr_data):
    invalid_df = pd.concat([valid_pipr_data, valid_pipr_data], ignore_index=True)

    with pytest.raises(ValueError, match="Duplicate date"):
        validate_pipr_data(invalid_df)


def test_validate_pipr_data_available_measurement_missing(valid_pipr_data):
    invalid_df = valid_pipr_data.copy()
    invalid_df.loc[0, "index"] = None

    with pytest.raises(ValueError, match="Available index measurements contain missing values"):
        validate_pipr_data(invalid_df)