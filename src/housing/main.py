from housing.config import DATA_DIR
from housing.pipeline import (
    run_ashe_pipeline,
    run_housing_market_pipeline,
    run_pipr_pipeline,
    run_rental_affordability_pipeline,
    run_uk_hpi_pipeline,
)
from housing.storage.postgres import (
    initialise_database,
    load_gold_data_to_postgres,
)
from housing.storage.staging import (
    load_ashe_to_staging,
    load_hpi_to_staging,
    load_pipr_to_staging,
)


def main() -> None:
    """Run the complete UK Housing Intelligence pipeline."""

    # 1. Process source data into Silver
    run_uk_hpi_pipeline(DATA_DIR / "uk_house_price_index.xlsx")
    run_pipr_pipeline(DATA_DIR / "ons_private_rent_index.xlsx")

    ashe_dir = DATA_DIR / "ashe_table_8_2026"

    run_ashe_pipeline(
        ashe_dir / "PROV - Home Geography Table 8.1a   Weekly pay - Gross 2026.xlsx",
        ashe_dir / "PROV - Home Geography Table 8.1b   Weekly pay - Gross 2026 CV.xlsx",
    )

    # 2. Initialise PostgreSQL
    initialise_database()

    # 3. Load Silver datasets into PostgreSQL staging
    hpi_count = load_hpi_to_staging()
    pipr_count = load_pipr_to_staging()
    ashe_count = load_ashe_to_staging()
    
    # 4. Build Gold datasets using Python (temporary, until dbt is integrated)
    run_housing_market_pipeline()
    run_rental_affordability_pipeline()

    # 5. Load Python Gold datasets into PostgreSQL
    housing_count, affordability_count = load_gold_data_to_postgres()

    print("Pipeline completed successfully")
    print(f"HPI staging records loaded: {hpi_count}")
    print(f"PIPR staging records loaded: {pipr_count}")
    print(f"ASHE staging records loaded: {ashe_count}")
    print(f"Housing market records loaded: {housing_count}")
    print(f"Rental affordability records loaded: {affordability_count}")


if __name__ == "__main__":
    main()