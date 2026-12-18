import pandas as pd


def validate_uk_hpi_indices(df: pd.DataFrame) -> None:
    """Validate transformed UK HPI index data."""

    required_columns = [
        "reference_date",
        "area_code",
        "area_name",
        "price_index",
        "observation_status",
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    if df.empty:
        raise ValueError("UK HPI dataset is empty.")

    if df[required_columns].isna().any().any():
        raise ValueError("UK HPI dataset contains missing values.")

    if df.duplicated(subset=["reference_date", "area_code"]).any():
        raise ValueError("Duplicate date and geography combinations found.")

    if (df["price_index"] <= 0).any():
        raise ValueError("Price index values must be greater than zero.")