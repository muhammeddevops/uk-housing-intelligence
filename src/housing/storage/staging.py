import pandas as pd

from housing.config import SILVER_DATA_DIR
from housing.storage.postgres import get_connection


def load_hpi_to_staging() -> int:
    """Load HPI Silver data into the PostgreSQL staging table."""

    file_path = SILVER_DATA_DIR / "uk_hpi" / "uk_hpi_indices.parquet"
    df = pd.read_parquet(file_path)

    records = df.astype(object).where(pd.notna(df), None).itertuples(
        index=False,
        name=None,
    )

    copy_query = """
        COPY staging.stg_uk_hpi (
            reference_date,
            area_code,
            area_name,
            price_index,
            observation_status            
        
        )
        FROM STDIN
    """

    connection = get_connection()

    try:
        with connection, connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE staging.stg_uk_hpi")

            with cursor.copy(copy_query) as copy:
                for record in records:
                    copy.write_row(record)


    finally:
        connection.close()

    return len(df)


def load_pipr_to_staging() -> int:
    """Load PIPR Silver data into the PostgreSQL staging table."""

    file_path = SILVER_DATA_DIR / "pipr" / "pipr_data.parquet"
    df = pd.read_parquet(file_path)

    records = df.astype(object).where(pd.notna(df), None).itertuples(
        index=False,
        name=None,
    )

    copy_query = """
        COPY staging.stg_pipr (
            reference_date,
            area_code,
            area_name,
            region_or_country_name,
            property_category,
            index_status,
            index,
            monthly_change_status,
            monthly_change,
            annual_change_status,
            annual_change,
            rental_price_status,
            rental_price       
        )
        FROM STDIN
    """

    connection = get_connection()

    try:
        with connection, connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE staging.stg_pipr")

            with cursor.copy(copy_query) as copy:
                for record in records:
                    copy.write_row(record)
    finally:
        connection.close()

    return len(df)


def load_ashe_to_staging() -> int:
    """Load ASHE Silver data into the PostgreSQL staging table."""

    file_path = SILVER_DATA_DIR / "ashe" / "ashe_earnings.parquet"
    df = pd.read_parquet(file_path)

    records = df.astype(object).where(pd.notna(df), None).itertuples(
        index=False,
        name=None,
    )

    copy_query = """
        COPY staging.stg_ashe (
            area_name,
            area_code,
            median_earnings,
            median_cv,
            median_status,
            mean_earnings,
            mean_cv,
            mean_status        
        )
        FROM STDIN
    """

    connection = get_connection()

    try:
        with connection, connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE staging.stg_ashe")

            with cursor.copy(copy_query) as copy:
                for record in records:
                    copy.write_row(record)

    finally:
        connection.close()


    return len(df)