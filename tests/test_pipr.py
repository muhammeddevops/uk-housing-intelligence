import pandas as pd

from housing.ingestion.pipr import extract_pipr_data


def test_extract_pipr_data(tmp_path):
    source_path = tmp_path / "pipr.xlsx"

    expected_df = pd.DataFrame({
        "Time period": ["2026-01-01"],
        "Area code": ["E07000244"],
        "Area name": ["Preston"],
    })

    expected_df.to_excel(
        source_path,
        sheet_name="Table 1",
        index=False,
        startrow=2,
    )

    actual_df = extract_pipr_data(source_path)

    pd.testing.assert_frame_equal(actual_df, expected_df)