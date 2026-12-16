import pandas as pd

REQUIRED_COLUMNS = [
    "area_name",
    "area_code",
    "median_earnings",
    "median_cv",
    "median_status",
    "mean_earnings",
    "mean_cv",
    "mean_status",
]

def validate_ashe_data(df: pd.DataFrame) -> None:
    """Validate the structure and quality of transformed ASHE data."""

    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    if df.empty:
        raise ValueError("ASHE dataset cannot be empty")

    