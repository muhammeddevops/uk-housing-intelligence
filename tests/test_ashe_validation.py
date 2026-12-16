import pandas as pd
import pytest

from housing.validation.ashe import validate_ashe_data


def test_validate_ashe_data_accepts_valid_columns():
    df = pd.DataFrame(
        [
            {
                "area_name": "Lancaster",
                "area_code": "E07000121",
                "median_earnings": 700.0,
                "median_cv": 4.0,
                "median_status": "precise",
                "mean_earnings": 800.0,
                "mean_cv": 3.0,
                "mean_status": "precise",
            }
        ]
    )

    validate_ashe_data(df)


def test_validate_ashe_data_rejects_missing_columns():
    df = pd.DataFrame(
        columns=[
            "area_name",
            "area_code",
            "median_earnings",
        ]
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns"
    ):
        validate_ashe_data(df)


def test_validate_ashe_data_rejects_empty_dataset():
    df = pd.DataFrame(
        columns=[
            "area_name",
            "area_code",
            "median_earnings",
            "median_cv",
            "median_status",
            "mean_earnings",
            "mean_cv",
            "mean_status",
        ]
    )

    with pytest.raises(ValueError, match="ASHE dataset cannot be empty"):
        validate_ashe_data(df)