import pandas as pd


def transform_housing_market(
        hpi_df: pd.DataFrame,
        pipr_df: pd.DataFrame,
) -> pd.DataFrame:
    """Combine house price and private rental data into a monthly housing dataset."""

    # Keep only the overall property category from PIPR.
    pipr_overall = pipr_df[
        pipr_df["property_category"] == "overall"
    ].copy()

    # Select the columns needed from each dataset.
    hpi = hpi_df[
        [
            "reference_date",
            "area_code",
            "area_name",
            "price_index",
            "observation_status",
        ]
    ].copy()

    pipr = pipr_overall[
        [
            "reference_date",
            "area_code",
            "index",
            "rental_price",
            "index_status",
            "rental_price_status",
            "monthly_change",
            "annual_change",
            "monthly_change_status",
            "annual_change_status",
        ]
    ].copy()


    # Rename columns to make their meaning clear in the Gold dataset.
    hpi = hpi.rename(
        columns={
            "price_index": "house_price_index",
            "observation_status": "house_price_status",
        }
    )

    pipr = pipr.rename(
        columns={
            "index": "rental_price_index",
            "index_status": "rental_index_status",
            "monthly_change": "monthly_rent_change",
            "annual_change": "annual_rent_change",
            "monthly_change_status": "monthly_rent_change_status",
            "annual_change_status": "annual_rent_change_status",
        }
    )


    # Combine both datasets using geography and reference date.
    gold_df = hpi.merge(
        pipr,
        on=["reference_date", "area_code"],
        how="inner",
    )

    return gold_df

