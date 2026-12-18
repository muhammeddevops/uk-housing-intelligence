from pathlib import Path

import pandas as pd

from housing.ingestion.ashe import extract_ashe_data
from housing.transformation.ashe import transform_ashe_data

DATA_DIR = Path("data/ashe_table_8_2026")


def test_transform_ashe_data():
    earnings_path = DATA_DIR / (
        "PROV - Home Geography Table 8.1a   Weekly pay - Gross 2026.xlsx"
    )
    cv_path = DATA_DIR / (
        "PROV - Home Geography Table 8.1b   Weekly pay - Gross 2026 CV.xlsx"
    )


    earnings_df = extract_ashe_data(earnings_path)
    cv_df = extract_ashe_data(cv_path)


    transformed_df = transform_ashe_data(earnings_df, cv_df)

    expected_columns = [
        "area_name",
        "area_code",
        "median_earnings",
        "median_cv",
        "median_status",
        "mean_earnings",
        "mean_cv",
        "mean_status",
    ]

    assert transformed_df.columns.tolist() == expected_columns

    scilly = transformed_df.loc[transformed_df["area_name"].str.strip() == "Isles of Scilly"]


    assert len(scilly) == 1
    assert pd.isna(scilly.iloc[0]["median_earnings"])
    assert scilly.iloc[0]["median_status"] == "unreliable"
    assert scilly.iloc[0]["mean_earnings"] == 741.8
    assert scilly.iloc[0]["mean_status"] == "acceptable"

    # Geography codes should not contain leading apostrophes.
    assert not transformed_df["area_code"].str.startswith("'").any()

    # Geography codes should not contain missing values.
    assert transformed_df["area_code"].notna().all()

    # Geography names should not contain leading or trailing whitespace.
    assert transformed_df["area_name"].eq(
        transformed_df["area_name"].str.strip()
    ).all()
