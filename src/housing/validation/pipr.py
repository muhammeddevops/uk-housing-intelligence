import pandas as pd


REQUIRED_COLUMNS = [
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

def validate_pipr_data(df: pd.DataFrame) -> None:
    """Validate transformed ONS private rent data."""

    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    if df.empty:
        raise ValueError("PIPR dataset is empty.")

    if df[["reference_date", "Area name"]].isna().any().any():
        raise ValueError("PIPR dataset contains missing dates or area names.")

    if df.duplicated(
        subset=["reference_date", "Area code", "Area name", "property_category"]
    ).any():
        raise ValueError("Duplicate date, geography and property category combinations found.")

    status_columns = [
        "index_status",
        "monthly_change_status",
        "annual_change_status",
        "rental_price_status",
    ]

    valid_statuses = ["available", "unavailable", "not_applicable"]

    for column in status_columns:
        if not df[column].isin(valid_statuses).all():
            raise ValueError({f"Invalid observation status in {column}."})

    
    measurement_columns = {
        "index": "index_status",
        "monthly_change": "monthly_change_status",
        "annual_change": "annual_change_status",
        "rental_price": "rental_price_status",
    }

    for measure, status in measurement_columns.items():
        available = df[status] == "available"

        if df.loc[available, measure].isna().any():
            raise ValueError(f"Available {measure} measurements contain missing values")

        if df.loc[~available, measure].notna().any():
            raise ValueError(f"Unavailable {measure} measurements contain values.")