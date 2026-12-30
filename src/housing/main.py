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

    # 2. Build Gold datasets
    run_housing_market_pipeline()
    run_rental_affordability_pipeline()

    # 3. Initialise PostgreSQL and load Gold data
    initialise_database()
    housing_count, affordability_count = load_gold_data_to_postgres()

    print("Pipeline completed successfully")
    print(f"Housing market records loaded: {housing_count}")
    print(f"Rental affordability records loaded: {affordability_count}")


if __name__ == "__main__":
    main()