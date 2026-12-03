from pathlib import Path

import pandas as pd

PIPR_DATA_SHEET = "Table 1"
PIPR_HEADER_ROW = 2

def extract_pipr_data(source_path: Path) -> pd.DataFrame:
    """Extract ONS Private Rent Index data from the source workbook."""

    return pd.read_excel(
        source_path,
        sheet_name=PIPR_DATA_SHEET,
        header=PIPR_HEADER_ROW,
    )

