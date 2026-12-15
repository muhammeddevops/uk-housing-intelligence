from pathlib import Path

import pandas as pd

ASHE_SHEET = "Full-Time"
ASHE_HEADER_ROW = 4


def extract_ashe_data(source_path: Path) -> pd.DataFrame:
    """Extract ASHE earnings data from the source workbook."""

    return pd.read_excel(
        source_path,
        sheet_name=ASHE_SHEET,
        header=ASHE_HEADER_ROW,
    )

