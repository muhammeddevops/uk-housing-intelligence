import pandas as pd
import pytest

from housing.transformation.pipr import transform_pipr_data


@pytest.fixture
def sample_pipr_data():
    """Create a small sample of raw ONS private rent data."""

    data = {
        "Time period": ["2026-01-01"],
        "Area code": ["E07000244"],
        "Area name": ["Preston"],
        "Region or country name": ["North West"],

        "Index": [105.4],
        "Monthly change": [0.5],
        "Annual change": [3.2],
        "Rental price": [950],

        "Index one bed": [104.2],
        "Monthly change one bed": [0.4],
        "Annual change one bed": [3.0],
        "Rental price one bed": [750],

        "Index two bed": [105.1],
        "Monthly change two bed": ["[x]"],
        "Annual change two bed": [3.1],
        "Rental price two bed": [850],

        "Index three bed": [106.0],
        "Monthly change three bed": [0.6],
        "Annual change three bed": [3.5],
        "Rental price three bed": [1000],

        "Index four or more bed": [107.0],
        "Monthly change four or more bed": [0.7],
        "Annual change four or more bed": [3.8],
        "Rental price four or more bed": [1200],

        "Index detached": [108.0],
        "Monthly change detached": [0.8],
        "Annual change detached": [4.0],
        "Rental price detached": [1300],

        "Index semidetached": [106.5],
        "Monthly change semidetached": [0.6],
        "Annual change semidetached": [3.6],
        "Rental price semidetached": [1100],

        "Index terraced": [105.8],
        "Monthly change terraced": [0.5],
        "Annual change terraced": [3.3],
        "Rental price terraced": [950],

        "Index flat maisonette": [104.8],
        "Monthly change flat maisonette": [0.3],
        "Annual change flat maisonette": [3.0],
        "Rental price flat maisonette": [900],
    }

    sample_df = pd.DataFrame(data)

    # Include a geoography marker to test its handling.
    sample_df["Area code"] = sample_df["Area code"].replace("E07000244", "[z]")

    return sample_df


def test_transform_pipr_data_structure(sample_pipr_data):
    transformed_df = transform_pipr_data(sample_pipr_data)


    assert len(transformed_df) == 9

    expected_columns = [
        "reference_date",
        "Area code",
        "Area name",
        "Region or country name",
        "property_category",
        "index_status",
        "index",
        "monthly_change_status",
        "monthly_change",
        "annual_change_status",
        "annual_change",
        "rental_price_status",
        "rental_price",
    ]

    assert transformed_df.columns.tolist() == expected_columns
    assert transformed_df["property_category"].nunique() == 9


def test_transform_pipr_data_values(sample_pipr_data):
    transformed_df = transform_pipr_data(sample_pipr_data)

    overall = transformed_df[
        transformed_df["property_category"] == "overall"
    ].iloc[0]

    assert overall["reference_date"] == pd.Timestamp("2026-01-01")
    assert overall["Area name"] == "Preston"
    assert overall["index"] == 105.4
    assert overall["monthly_change"] == 0.5
    assert overall["annual_change"] == 3.2
    assert overall["rental_price"] == 950



def test_transform_pipr_data_unavailable_measurement(sample_pipr_data):
    transformed_df = transform_pipr_data(sample_pipr_data)

    two_bed = transformed_df[
        transformed_df["property_category"] == "two_bed"
    ].iloc[0]

    assert pd.isna(two_bed["monthly_change"])
    assert two_bed["monthly_change_status"] == "unavailable"


def test_transform_pipr_data_geography_marker(sample_pipr_data):
    transformed_df = transform_pipr_data(sample_pipr_data)

    assert transformed_df["Area code"].isna().all()
    assert (transformed_df["Area name"] == "Preston").all()


def test_transform_pipr_data_numeric_types(sample_pipr_data):
    transformed_df = transform_pipr_data(sample_pipr_data)

    numeric_columns = [
        "index",
        "monthly_change",
        "annual_change",
        "rental_price"
    ]

    for column in numeric_columns:
        assert pd.api.types.is_numeric_dtype(transformed_df[column])

        