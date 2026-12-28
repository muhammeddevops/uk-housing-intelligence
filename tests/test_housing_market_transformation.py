import pandas as pd

from housing.gold.housing_market import transform_housing_market


def test_transform_housing_market():
    hpi_df = pd.DataFrame(
        {
            "reference_date": pd.to_datetime(
                ["2025-01-01", "2025-02-01"]
            ),
            "area_code": ["E92000001", "E92000001"],
            "area_name": ["England", "England"],
            "price_index": [125.0, 126.0],
            "observation_status": ["available", "available"],
        }
    )


    pipr_df = pd.DataFrame(
        {
            "reference_date": pd.to_datetime(
                ["2025-01-01", "2025-02-01", "2025-01-01"]
            ),
            "area_code": ["E92000001", "E92000001", "E92000001"],
            "property_category": ["overall", "overall", "one_bed"],
            "index": [110.0, 111.0, 115.0],
            "rental_price": [900.0, 905.0, 750.0],
            "index_status": ["available"] * 3,
            "rental_price_status": ["available"] * 3,
            "monthly_change": [0.5, 0.6, 0.4],
            "annual_change": [4.0, 4.2, 3.5],
            "monthly_change_status": ["available"] * 3,
            "annual_change_status": ["available"] * 3,
        }
    )

    result = transform_housing_market(hpi_df, pipr_df)


    assert len(result) == 2
    assert result["area_code"].eq("E92000001").all()
    assert result["rental_price_index"].tolist() == [110.0, 111.0]
    assert "house_price_index" in result.columns
    assert "monthly_rent_change" in result.columns



def test_transform_housing_market_preserves_missing_values():
    hpi_df = pd.DataFrame(
        {
            "reference_date": pd.to_datetime(["2025-01-01"]),
            "area_code": ["E92000001"],
            "area_name": ["England"],
            "price_index": [125.0],
            "observation_status": ["available"],
        }
    )


    pipr_df = pd.DataFrame(
        {
            "reference_date": pd.to_datetime(["2025-01-01"]),
            "area_code": ["E92000001"],
            "property_category": ["overall"],
            "index": [None],
            "rental_price": [None],
            "index_status": ["unavailable"],
            "rental_price_status": ["unavailable"],
            "monthly_change": [None],
            "annual_change": [None],
            "monthly_change_status": ["unavailable"],
            "annual_change_status": ["unavailable"],
        }
    )

    result = transform_housing_market(hpi_df, pipr_df)

    assert pd.isna(result.loc[0, "rental_price_index"])
    assert pd.isna(result.loc[0, "rental_price"])
    assert result.loc[0, "rental_index_status"] == "unavailable"
    assert result.loc[0, "rental_price_status"] == "unavailable"
     