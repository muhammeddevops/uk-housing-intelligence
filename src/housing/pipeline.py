from pathlib import Path

from housing.config import BRONZE_DATA_DIR, SILVER_DATA_DIR
from housing.ingestion.pipr import extract_pipr_data
from housing.ingestion.uk_hpi import extract_uk_hpi_indices
from housing.storage.local import store_bronze_file, store_silver_parquet
from housing.transformation.pipr import transform_pipr_data
from housing.transformation.uk_hpi import transform_uk_hpi_indices
from housing.validation.pipr import validate_pipr_data
from housing.validation.uk_hpi import validate_uk_hpi_indices


def run_uk_hpi_pipeline(source_path: Path) -> Path:
    """Run the UK HPI ingestion and transformation pipeline."""

    bronze_path = BRONZE_DATA_DIR / "uk_hpi" / source_path.name
    silver_path = SILVER_DATA_DIR / "uk_hpi" / "uk_hpi_indices.parquet"

    store_bronze_file(source_path, bronze_path)

    raw_df = extract_uk_hpi_indices(bronze_path)

    transformed_df = transform_uk_hpi_indices(raw_df)

    validate_uk_hpi_indices(transformed_df)

    return store_silver_parquet(transformed_df, silver_path)


def run_pipr_pipeline(source_path: Path) -> Path:
    """Run the PIPR ingestion and transformation pipeline."""

    bronze_path = BRONZE_DATA_DIR / "pipr" / source_path.name
    silver_path = SILVER_DATA_DIR / "pipr" / "pipr_data.parquet"

    store_bronze_file(source_path, bronze_path)

    raw_df = extract_pipr_data(bronze_path)
    transformed_df = transform_pipr_data(raw_df)
    validate_pipr_data(transformed_df)

    return store_silver_parquet(transformed_df, silver_path)


