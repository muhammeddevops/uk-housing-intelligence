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


def test_validate_ashe_data_rejects_missing_area_name():
    df = pd.DataFrame({
        "area_name": [None],
        "area_code": ["E07000121"],
        "median_earnings": [700.0],
        "median_cv": [4.0],
        "median_status": ["precise"],
        "mean_earnings": [800.0],
        "mean_cv": [3.0],
        "mean_status": ["precise"],
    })

    with pytest.raises(ValueError, match="ASHE area names cannot contain missing values"):
        validate_ashe_data(df)


def test_validate_ashe_data_rejects_missing_area_code():
    df = pd.DataFrame({
        "area_name": ["Lancaster"],
        "area_code": [None],
        "median_earnings": [700.0],
        "median_cv": [4.0],
        "median_status": ["precise"],
        "mean_earnings": [800.0],
        "mean_cv": [3.0],
        "mean_status": ["precise"],
    })

    with pytest.raises(ValueError, match="ASHE area codes cannot contain missing values"):
        validate_ashe_data(df)


def test_validate_ashe_data_rejects_duplicate_area_codes():
    df = pd.DataFrame({
        "area_name": ["Lancaster", "Preston"],
        "area_code": ["E07000121", "E07000121"],
        "median_earnings": [700.0, 720.0],
        "median_cv": [4.0, 5.0],
        "median_status": ["precise", "precise"],
        "mean_earnings": [800.0, 820.0],
        "mean_cv": [3.0, 4.0],
        "mean_status": ["precise", "precise"],
    })

    with pytest.raises(ValueError, match="ASHE area codes must be unique"):
        validate_ashe_data(df)


def test_validate_ashe_data_rejects_negative_median_earnings():
    df = pd.DataFrame({
        "area_name": ["Lancaster"],
        "area_code": ["E07000121"],
        "median_earnings": [-700.0],
        "median_cv": [4.0],
        "median_status": ["precise"],
        "mean_earnings": [800.0],
        "mean_cv": [3.0],
        "mean_status": ["precise"],        
    })

    with pytest.raises(ValueError, match="median_earnings cannot contain negative values"):
        validate_ashe_data(df)


def test_validate_ashe_data_accepts_missing_earnings_values():
    df = pd.DataFrame({
        "area_name": ["Isles of Scilly"],
        "area_code": ["E06000053"],
        "median_earnings": [None],
        "median_cv": [None],
        "median_status": ["unreliable"],
        "mean_earnings": [741.8],
        "mean_cv": [12.0],
        "mean_status": ["acceptable"],
    })

    validate_ashe_data(df)


def test_validate_ashe_data_rejects_negative_mean_earnings():
    df = pd.DataFrame({
        "area_name": ["Lancaster"],
        "area_code": ["E07000121"],
        "median_earnings": [700.0],
        "median_cv": [4.0],
        "median_status": ["precise"],
        "mean_earnings": [-800.0],
        "mean_cv": [3.0],
        "mean_status": ["precise"],        
    })

    with pytest.raises(ValueError, match="mean_earnings cannot contain negative values"):
        validate_ashe_data(df)



def test_validate_ashe_data_rejects_negative_median_cv():
    df = pd.DataFrame({
        "area_name": ["Lancaster"],
        "area_code": ["E07000121"],
        "median_earnings": [700.0],
        "median_cv": [-4.0],
        "median_status": ["precise"],
        "mean_earnings": [800.0],
        "mean_cv": [3.0],
        "mean_status": ["precise"],        
    })

    with pytest.raises(ValueError, match="median_cv cannot contain negative values"):
        validate_ashe_data(df)

def test_validate_ashe_data_rejects_negative_mean_cv():
    df = pd.DataFrame({
        "area_name": ["Lancaster"],
        "area_code": ["E07000121"],
        "median_earnings": [700.0],
        "median_cv": [4.0],
        "median_status": ["precise"],
        "mean_earnings": [800.0],
        "mean_cv": [-3.0],
        "mean_status": ["precise"],        
    })

    with pytest.raises(ValueError, match="mean_cv cannot contain negative values"):
        validate_ashe_data(df)


@pytest.mark.parametrize("status_column", ["median_status", "mean_status"])
def test_validate_ashe_data_rejects_invalid_status(status_column):
    df = pd.DataFrame({
        "area_name": ["Lancaster"],
        "area_code": ["E07000121"],
        "median_earnings": [700.0],
        "median_cv": [4.0],
        "median_status": ["precise"],
        "mean_earnings": [800.0],
        "mean_cv": [3.0],
        "mean_status": ["precise"],
    })

    df.loc[0, status_column] = "invalid_status"

    with pytest.raises(
        ValueError,
        match=f"{status_column} contains invalid statuses"
    ):
        validate_ashe_data(df)