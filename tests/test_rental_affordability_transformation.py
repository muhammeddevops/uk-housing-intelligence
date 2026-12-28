import pandas as pd
import pytest

from housing.gold.rental_affordability import transform_rental_affordability


def test_transform_rental_affordability():
    ashe_df = pd.DataFrame(
        {
            "area_code": ["E12000001", "E12000002"],
            "area_name": ["North East", "North West"],
            "median_earnings": [600, 650],
        }
    )

    pipr_df = pd.DataFrame(
        {
            "area_code": ["E12000001", "E12000002", "E12000001"],
            "property_category": ["overall", "overall", "one_bed"],
            "reference_date": pd.to_datetime(
                ["2026-09-01", "2026-09-01", "2026-09-01"]
            ),
            "rental_price": [700, 750, 500],
        }
    )

    result = transform_rental_affordability(ashe_df, pipr_df)

    assert len(result) == 2
    assert result["area_code"].tolist() == ["E12000001", "E12000002"]

    assert result.loc[0, "monthly_rent"] == 700
    assert result.loc[0, "annual_rent"] == 8400
    assert result.loc[0, "median_monthly_earnings"] == pytest.approx(2600)
    assert result.loc[0, "rent_to_earnings_ratio"] == pytest.approx(8400 / (600 * 52) * 100)


def test_transform_rental_affordability_preserves_missing_rents():
    ashe_df = pd.DataFrame(
        {
            "area_code": ["E12000001", "E12000002"],
            "area_name": ["North East", "North West"],
            "median_earnings": [600, 650],
        }
    )

    pipr_df = pd.DataFrame(
        {
            "area_code": ["E12000001"],
            "property_category": ["overall"],
            "reference_date": pd.to_datetime(["2026-09-01"]),
            "rental_price": [700],
        }
    )

    result = transform_rental_affordability(ashe_df, pipr_df)


    assert len(result) == 2
    assert pd.isna(result.loc[1, "monthly_rent"])
    assert pd.isna(result.loc[1, "annual_rent"])
    assert pd.isna(result.loc[1, "rent_to_earnings_ratio"])

    
