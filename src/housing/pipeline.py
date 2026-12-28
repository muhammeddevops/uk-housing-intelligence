from pathlib import Path

import pandas as pd

from housing.config import BRONZE_DATA_DIR, GOLD_DATA_DIR, SILVER_DATA_DIR
from housing.gold.housing_market import transform_housing_market
from housing.gold.rental_affordability import transform_rental_affordability
from housing.ingestion.ashe import extract_ashe_data
from housing.ingestion.pipr import extract_pipr_data
from housing.ingestion.uk_hpi import extract_uk_hpi_indices
from housing.storage.local import store_bronze_file, store_parquet
from housing.transformation.ashe import transform_ashe_data
from housing.transformation.pipr import transform_pipr_data
from housing.transformation.uk_hpi import transform_uk_hpi_indices
from housing.validation.ashe import validate_ashe_data
from housing.validation.housing_market import validate_housing_market_data
from housing.validation.pipr import validate_pipr_data
from housing.validation.rental_affordability import (
    validate_rental_affordability_data,
)
from housing.validation.uk_hpi import validate_uk_hpi_indices


def run_uk_hpi_pipeline(source_path: Path) -> Path:
    """Run the UK HPI ingestion and transformation pipeline."""

    bronze_path = BRONZE_DATA_DIR / "uk_hpi" / source_path.name
    silver_path = SILVER_DATA_DIR / "uk_hpi" / "uk_hpi_indices.parquet"

    store_bronze_file(source_path, bronze_path)

    raw_df = extract_uk_hpi_indices(bronze_path)

    transformed_df = transform_uk_hpi_indices(raw_df)

    validate_uk_hpi_indices(transformed_df)

    return store_parquet(transformed_df, silver_path)


def run_pipr_pipeline(source_path: Path) -> Path:
    """Run the PIPR ingestion and transformation pipeline."""

    bronze_path = BRONZE_DATA_DIR / "pipr" / source_path.name
    silver_path = SILVER_DATA_DIR / "pipr" / "pipr_data.parquet"

    store_bronze_file(source_path, bronze_path)

    raw_df = extract_pipr_data(bronze_path)
    transformed_df = transform_pipr_data(raw_df)
    validate_pipr_data(transformed_df)

    return store_parquet(transformed_df, silver_path)

def run_ashe_pipeline(earnings_source_path: Path, cv_source_path: Path,) -> Path:
    """Run the ASHE ingestion and transformation pipeline."""

    bronze_earnings_path = BRONZE_DATA_DIR / "ashe" / earnings_source_path.name
    
    bronze_cv_path = BRONZE_DATA_DIR / "ashe" / cv_source_path.name

    silver_path = SILVER_DATA_DIR / "ashe" / "ashe_earnings.parquet"

    store_bronze_file(earnings_source_path, bronze_earnings_path)
    store_bronze_file(cv_source_path, bronze_cv_path)

    earnings_df = extract_ashe_data(bronze_earnings_path)
    cv_df = extract_ashe_data(bronze_cv_path)

    transformed_df = transform_ashe_data(earnings_df, cv_df)

    validate_ashe_data(transformed_df)

    return store_parquet(transformed_df, silver_path)


def run_housing_market_pipeline() -> Path:
    """Build and store the Gold housing market dataset."""

    hpi_path = SILVER_DATA_DIR / "uk_hpi" / "uk_hpi_indices.parquet"
    pipr_path = SILVER_DATA_DIR / "pipr" / "pipr_data.parquet"
    gold_path = GOLD_DATA_DIR / "housing_market" / "housing_market.parquet"

    hpi_df = pd.read_parquet(hpi_path)
    pipr_df = pd.read_parquet(pipr_path)


    transformed_df = transform_housing_market(hpi_df, pipr_df)

    validate_housing_market_data(transformed_df)

    return store_parquet(transformed_df, gold_path)


def run_rental_affordability_pipeline() -> Path:
    """Build and store the Gold rental affordability dataset."""

    ashe_path = SILVER_DATA_DIR / "ashe" / "ashe_earnings.parquet"
    pipr_path = SILVER_DATA_DIR / "pipr" / "pipr_data.parquet"

    ashe_df = pd.read_parquet(ashe_path)
    pipr_df = pd.read_parquet(pipr_path)

    affordability_df = transform_rental_affordability(
        ashe_df,
        pipr_df,
    )


    validate_rental_affordability_data(affordability_df)

    output_path = GOLD_DATA_DIR / "rental_affordability" / "rental_affordability.parquet"

    store_parquet(affordability_df, output_path)

    return output_path

