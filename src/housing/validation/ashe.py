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

VALID_STATUSES = [
    "precise",
    "reasonably_precise",
    "acceptable",
    "unreliable",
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

    if df["area_name"].isna().any():
        raise ValueError("ASHE area names cannot contain missing values")

    if df["area_code"].isna().any():
        raise ValueError("ASHE area codes cannot contain missing values")

    if df["area_code"].duplicated().any():
        raise ValueError("ASHE area codes must be unique")

    earnings_columns = ["median_earnings", "mean_earnings"]
    cv_columns = ["median_cv", "mean_cv"]

    for column in earnings_columns:
        if (df[column].dropna() < 0).any():
            raise ValueError(f"{column} cannot contain negative values")

    for column in cv_columns:
        if (df[column].dropna() < 0).any():
            raise ValueError(f"{column} cannot contain negative values")


    status_columns = ["median_status", "mean_status"]

    for column in status_columns:
        invalid_statuses = df.loc[
            df[column].notna() & ~df[column].isin(VALID_STATUSES),
            column,
        ].unique()

        if len(invalid_statuses) > 0:
            raise ValueError(
                f"{column} contains invalid statuses: {invalid_statuses.tolist()}"
            )