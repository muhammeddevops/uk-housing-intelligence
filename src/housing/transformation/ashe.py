import pandas as pd

MEASUREMENTS = {
    "median": "Median",
    "mean": "Mean",
    "percentile_10": 10,
    "percentile_20": 20,
    "percentile_25": 25,
    "percentile_30": 30,
    "percentile_40": 40,
    "percentile_60": 60,
    "percentile_70": 70,
    "percentile_75": 75,
    "percentile_80": 80,
    "percentile_90": 90,
}

CV_THRESHOLDS = {
    "precise": 5,
    "reasonably_precise": 10,
    "acceptable": 20,
}

def convert_measurement_to_numeric(series: pd.Series) -> pd.Series:
    """Convert ASHE measurements to numeric values, handling unavailable estimates."""

    cleaned = series.replace("x", pd.NA)

    return pd.to_numeric(cleaned, errors="raise")




def classify_cv(cv: float | None) -> str:
    """Classify an earnings estimate using its coefficient of variation."""

    if pd.isna(cv):
        return "unreliable"

    if cv <= CV_THRESHOLDS["precise"]: return "precise"

    if cv <= CV_THRESHOLDS["reasonably_precise"]: return "reasonably_precise"

    if cv <= CV_THRESHOLDS["acceptable"]: return "acceptable"

    return "unreliable"



def transform_ashe_data(
        earnings_df: pd.DataFrame,
        cv_df: pd.DataFrame,
) -> pd.DataFrame:
    """Transform ASHE earnings and CV data into a standardised structure."""

    # Keep genuine geographical records.
    earnings_df = earnings_df.loc[earnings_df["Code"].notna()].copy()

    # Join earnings estimates with their corresponding CV values.
    combined_df = earnings_df.merge(
        cv_df,
        on=["Code", "Description"],
        suffixes=("_earnings", "_cv"),
        validate="one_to_one",
    )

    # Convert earnings measurements and CV values to numeric.
    for source_column in MEASUREMENTS.values():
        for suffix in ["earnings", "cv"]:
            column = f"{source_column}_{suffix}"
            combined_df[column] = convert_measurement_to_numeric(
                combined_df[column]
            )


    
    # Classify the reliability of each earnings measurement.
    for measurement, source_column in MEASUREMENTS.items():
        cv_column = f"{source_column}_cv"

        combined_df[f"{measurement}_status"] = (
            combined_df[cv_column].apply(classify_cv)
        )
 
    # Select and rename columns for the Silver dataset.
    silver_df = combined_df[
        [
            "Description",
            "Code",
            "Median_earnings",
            "Median_cv",
            "median_status",
            "Mean_earnings",
            "Mean_cv",
            "mean_status",            
        ]
    ].rename(
        columns={
            "Description": "area_name",
            "Code": "area_code",
            "Median_earnings": "median_earnings",
            "Median_cv": "median_cv",
            "Mean_earnings": "mean_earnings",
            "Mean_cv": "mean_cv",
        }
    )

    # Remove leading and trailing whitespace from geographical names.
    silver_df["area_name"] = silver_df["area_name"].str.strip()

    # Remove leading apostrophes from geographical codes.
    silver_df["area_code"] = silver_df["area_code"].str.replace(
        r"^'",
        "",
        regex=True,        
    )

    return silver_df