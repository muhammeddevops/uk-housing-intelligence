import pandas as pd

PROPERTY_CATEGORIES = {
    "overall": "",
    "one_bed": " one bed",
    "two_bed": " two bed",
    "three_bed": " three bed",
    "four_or_more_bed": " four or more bed",
    "detached": " detached",
    "semidetached": " semidetached",
    "terraced": " terraced",
    "flat_maisonette": " flat maisonette",
}

MEASURES = {
    "index": "Index",
    "monthly_change": "Monthly change",
    "annual_change": "Annual change",
    "rental_price": "Rental price",
}


def transform_pipr_data(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Transform ONS private rent data into a standardised strcuture"""

    df = raw_df.copy()

    # Standardise the reference date and geographical identifiers.
    df["reference_date"] = pd.to_datetime(df["Time period"], errors="raise")
    df["Area code"] = df["Area code"].replace("[z]", pd.NA)
    df["Region or country name"] = df["Region or country name"].replace("[z]", pd.NA)

    # Keep the geographical information shared by every property category.
    geography_columns = [
        "reference_date",
        "Area code",
        "Area name",
        "Region or country name",
    ]

    category_frames = []

    for category, suffix in PROPERTY_CATEGORIES.items():
        category_df = df[geography_columns].copy()
        category_df["property_category"] = category

        for measure, source_column in MEASURES.items():
            column_name = f"{source_column}{suffix}"
            raw_values = df[column_name]

            # Record why a measurement is missing before converting it.
            category_df[f"{measure}_status"] = (
                raw_values.astype("string")
                .str.strip()
                .map({"[x]": "unavailable", "[z]": "not_applicable"})
                .fillna("available")
            )

            # Convert measurements to numeric values.
            category_df[measure] = pd.to_numeric(
                raw_values.replace({"[x]": pd.NA, "[z]":pd.NA}),
                errors="coerce"
            )

        category_frames.append(category_df)

    # Combine all nine property categories.
    transformed_df = pd.concat(category_frames, ignore_index=True)

    # Standardise geographical column names.
    transformed_df = transformed_df.rename(
        columns={
            "Area code": "area_code",
            "Area name": "area_name",
            "Region or country name": "region_or_country_name",
        }
    )

    return transformed_df