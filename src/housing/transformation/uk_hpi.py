
import pandas as pd


AREA_CODE_MAPPING = {
    "United Kingdom": "K02000001",
    "Great Britain": "K03000001",
    "England": "E92000001",
    "Wales": "W92000004",
    "Scotland": "S92000003",
    "Northern Ireland": "N92000002",
    "North East": "E12000001",
    "North West": "E12000002",
    "Yorkshire and The Humber": "E12000003",
    "East Midlands": "E12000004",
    "West Midlands": "E12000005",
    "East": "E12000006",
    "London": "E12000007",
    "South East": "E12000008",
    "South West": "E12000009",
}

def transform_uk_hpi_indices(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Transform UK HPI index data from wide to long format."""

    df = raw_df.copy()

    # Extract the reference period and revision marker.
    period_parts = df["Time period"].astype(str).str.extract(
        r"^(?P<period>.+?)(?:\s*\[(?P<marker>[pr])\])?$"
    )

    # Convert the period into a datetime value.
    df["reference_date"] = pd.to_datetime(
        period_parts["period"],
        format="mixed",
    )

    # Convert revision markers into descriptive statuses.
    df["observation_status"] = (
        period_parts["marker"]
        .map({"p": "provisional", "r": "revised"})
        .fillna("unmarked")
    )

    # Remove the original time period column.
    df = df.drop(columns=["Time period"])

     # Clean geographical column names.
    df.columns = (
        df.columns
        .str.replace(r"\s*\[note \d+\]", "", regex=True)
        .str.strip()
    )

    # Reshape geographical columns into individual rows.
    df = df.melt(
        id_vars=["reference_date", "observation_status"],
        var_name="area_name",
        value_name="price_index",
    )

    df["area_code"] = df["area_name"].map(AREA_CODE_MAPPING)


    return df[
        ["reference_date", "area_code", "area_name", "price_index", "observation_status"]
    ]
