import pandas as pd


def transform_rental_affordability(
        ashe_df: pd.DataFrame,
        pipr_df: pd.DataFrame,
) -> pd.DataFrame:
    """Combine ASHE earnings and the latest PIPR rental data."""


    # Filter PIPR to overall rental observations.
    overall_rents = pipr_df[
        pipr_df["property_category"] == "overall"
    ].copy()

    # Select the latest available rental observation.
    latest_date = overall_rents["reference_date"].max()

    latest_rents = overall_rents[
        overall_rents["reference_date"] == latest_date
    ]

    # Select only the columns required for affordability analysis.
    latest_rents = latest_rents[
        ["area_code", "reference_date", "rental_price"]
    ].rename(
        columns={
            "reference_date": "rental_reference_date",
            "rental_price": "monthly_rent",            
        }
    )

    earnings = ashe_df[
        ["area_code", "area_name", "median_earnings"]
    ].rename(
        columns={"median_earnings": "median_weekly_earnings"}
    )

    # Keep every ASHE geography, even when no rental match exists.
    affordability_df = earnings.merge(
        latest_rents,
        on="area_code",
        how="left"
    )

    # Calculate monthly and annual earnings and rental costs.
    affordability_df["median_monthly_earnings"] = (
        affordability_df["median_weekly_earnings"] * 52 / 12
    )

    affordability_df["annual_rent"] = (
        affordability_df["monthly_rent"] * 12
    )

    affordability_df["rent_to_earnings_ratio"] = (
        affordability_df["annual_rent"] / (affordability_df["median_weekly_earnings"] * 52) * 100
    )



    return affordability_df[
        [
            "area_code",
            "area_name",
            "rental_reference_date",
            "median_weekly_earnings",
            "median_monthly_earnings",
            "monthly_rent",
            "annual_rent",
            "rent_to_earnings_ratio",            
        ]
    ]