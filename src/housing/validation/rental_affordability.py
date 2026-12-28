import pandas as pd

REQUIRED_COLUMNS = [
    "area_code",
    "area_name",
    "rental_reference_date",
    "median_weekly_earnings",
    "median_monthly_earnings",
    "monthly_rent",
    "annual_rent",
    "rent_to_earnings_ratio",
]


def validate_rental_affordability_data(df: pd.DataFrame) -> None:
    """Validate the Gold rental affordability dataset."""


    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    if df.empty:
        raise ValueError("Rental affordability dataset is empty.")

    if df[["area_code", "area_name"]].isna().any().any():
        raise ValueError("Rental affordability dataset contains missing key fields.")

    if df["area_code"].duplicated().any():
        raise ValueError("Duplicate geographical areas found.")

    if (df["median_weekly_earnings"].dropna() <= 0).any():
        raise ValueError("Median weekly earnings must be positive.")

    if (df["monthly_rent"].dropna() < 0).any():
        raise ValueError("Monthly rent cannot be negative")

    if (df["rent_to_earnings_ratio"].dropna() < 0).any():
        raise ValueError("Rent-to-earnings ratio cannot be negative")