import pandas as pd

REQUIRED_COLUMNS = [
    "reference_date",
    "area_code",
    "area_name",
    "house_price_index",
    "house_price_status",
    "rental_price_index",
    "rental_price",
    "rental_index_status",
    "rental_price_status",
    "monthly_rent_change",
    "annual_rent_change",
    "monthly_rent_change_status",
    "annual_rent_change_status",
]


def validate_housing_market_data(df: pd.DataFrame) -> None:
    """Validate the combined Gold housing market dataset."""

    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    if df.empty:
        raise ValueError("Housing market dataset is empty.")

    if df[["reference_date", "area_code", "area_name"]].isna().any().any():
        raise ValueError("Housing market dataset contains missing key fields.")

    if df.duplicated(subset=["reference_date", "area_code"]).any():
        raise ValueError("Duplicate geography and reference date combinations found.")