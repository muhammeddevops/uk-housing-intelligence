import pandas as pd
import psycopg

from housing.config import (
    DB_HOST,
    DB_NAME,
    DB_PASSWORD,
    DB_PORT,
    DB_USER,
    HOUSING_MARKET_GOLD_PATH,
    PROJECT_ROOT,
    RENTAL_AFFORDABILITY_GOLD_PATH,
)


def get_connection() -> psycopg.Connection:
    """Create and return a PostgreSQL database connection."""

    connection = psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )

    return connection



def initialise_database() -> None:
    """Create the database schemas and tables using the SQL schema files."""

    sql_files = [
        PROJECT_ROOT / "sql" / "create_tables.sql",
        PROJECT_ROOT / "sql" / "create_staging_tables.sql"
    ]

    connection = get_connection()

    try:
        with connection:
            for sql_path in sql_files:
                sql_script = sql_path.read_text()
                connection.execute(sql_script)
    finally:
        connection.close()



def load_housing_market_data() -> int:
    """Load housing market Gold data into PostgreSQL."""

    df = pd.read_parquet(HOUSING_MARKET_GOLD_PATH)

    records = df.astype(object).where(pd.notna(df), None).itertuples(
        index=False,
        name=None,
    )

    insert_query = """
        INSERT INTO housing_market (
            reference_date,
            area_code,
            area_name,
            house_price_index,
            house_price_status,
            rental_price_index,
            rental_price,
            rental_index_status,
            rental_price_status,
            monthly_rent_change,
            annual_rent_change,
            monthly_rent_change_status,
            annual_rent_change_status
        
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s        
        )
        ON CONFLICT (reference_date, area_code)
        DO UPDATE SET
            area_name = EXCLUDED.area_name,
            house_price_index = EXCLUDED.house_price_index,
            house_price_status = EXCLUDED.house_price_status,
            rental_price_index = EXCLUDED.rental_price_index,
            rental_price = EXCLUDED.rental_price,
            rental_index_status = EXCLUDED.rental_index_status,
            rental_price_status = EXCLUDED.rental_price_status,
            monthly_rent_change = EXCLUDED.monthly_rent_change,
            annual_rent_change = EXCLUDED.annual_rent_change,
            monthly_rent_change_status = EXCLUDED.monthly_rent_change_status,
            annual_rent_change_status = EXCLUDED.annual_rent_change_status
    """

    connection = get_connection()

    try:
        with connection, connection.cursor() as cursor:
            cursor.executemany(insert_query, records)

    finally:
        connection.close()


    return len(df)


def load_rental_affordability_data() -> int:
    """Load rental affordability Gold data into PostgreSQL"""

    df = pd.read_parquet(RENTAL_AFFORDABILITY_GOLD_PATH)

    records = df.astype(object).where(pd.notna(df), None).itertuples(
        index=False,
        name=None,
    )

    insert_query = """
        INSERT INTO rental_affordability (
            area_code,
            area_name,
            rental_reference_date,
            median_weekly_earnings,
            median_monthly_earnings,
            monthly_rent,
            annual_rent,
            rent_to_earnings_ratio
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (area_code)
        DO UPDATE SET
            area_name = EXCLUDED.area_name,
            rental_reference_date = EXCLUDED.rental_reference_date,
            median_weekly_earnings = EXCLUDED.median_weekly_earnings,
            median_monthly_earnings = EXCLUDED.median_monthly_earnings,
            monthly_rent = EXCLUDED.monthly_rent,
            annual_rent = EXCLUDED.annual_rent,
            rent_to_earnings_ratio = EXCLUDED.rent_to_earnings_ratio
    """

    connection = get_connection()


    try:
        with connection, connection.cursor() as cursor:
            cursor.executemany(insert_query, records)

    finally:
        connection.close()

    return len(df)


def load_gold_data_to_postgres() -> tuple[int, int]:
    """Load all Gold datasets into PostgreSQL."""

    housing_market_count = load_housing_market_data()
    rental_affordability_count = load_rental_affordability_data()

    return housing_market_count, rental_affordability_count