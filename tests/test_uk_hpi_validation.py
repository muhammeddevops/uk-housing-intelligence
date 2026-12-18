import pandas as pd
import pytest

from housing.validation.uk_hpi import validate_uk_hpi_indices


def create_valid_df():
    return pd.DataFrame(
        {
            "reference_date": pd.to_datetime(["2025-01-01", "2025-02-01"]),
            "area_code": ["N92000002", "K02000001"],
            "area_name": ["United Kingdom", "England"],
            "price_index": [100.1, 101.2],
            "observation_status": ["unmarked", "unmarked"],
        }
    )

def test_validate_uk_hpi_indices_valid_data():
    df = create_valid_df()

    validate_uk_hpi_indices(df)


def test_validate_uk_hpi_indices_rejects_empty_data():
    df = create_valid_df().iloc[0:0]

    with pytest.raises(ValueError, match="empty"):
        validate_uk_hpi_indices(df)



def test_validate_uk_hpi_indices_rejects_missing_values():
    df = create_valid_df()
    df.loc[0, "price_index"] = None

    with pytest.raises(ValueError, match="missing values"):
        validate_uk_hpi_indices(df)


def test_validate_uk_hpi_indices_rejects_duplicates():
    df = create_valid_df()
    df.loc[1, "reference_date"] = df.loc[0, "reference_date"]
    df.loc[1, "area_code"] = df.loc[0, "area_code"]

    with pytest.raises(ValueError, match="Duplicate"):
        validate_uk_hpi_indices(df)


def test_validate_uk_hpi_indices_rejects_non_positive_indices():
    df = create_valid_df()
    df.loc[0, "price_index"] = 0

    with pytest.raises(ValueError, match="greater than zero"):
        validate_uk_hpi_indices(df)


def test_validate_uk_hpi_indices_rejects_missing_columns():
    df = create_valid_df().drop(columns=["price_index"])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_uk_hpi_indices(df)


def test_validate_uk_hpi_indices_rejects_missing_area_code():
    df = create_valid_df()
    df.loc[0, "area_code"] = None

    with pytest.raises(ValueError, match="missing values"):
        validate_uk_hpi_indices(df)
