CREATE SCHEMA IF NOT EXISTS staging;

CREATE TABLE IF NOT EXISTS staging.stg_uk_hpi (
    reference_date DATE NOT NULL,
    area_code TEXT,
    area_name TEXT,
    price_index DOUBLE PRECISION,
    observation_status TEXT
);

CREATE TABLE IF NOT EXISTS staging.stg_pipr (
    reference_date DATE NOT NULL,
    area_code TEXT,
    area_name TEXT,
    region_or_country_name TEXT,
    property_category TEXT,
    index_status TEXT,
    index DOUBLE PRECISION,
    monthly_change_status TEXT,
    monthly_change DOUBLE PRECISION,
    annual_change_status TEXT,
    annual_change DOUBLE PRECISION,
    rental_price_status TEXT,
    rental_price DOUBLE PRECISION
);

CREATE TABLE IF NOT EXISTS staging.stg_ashe (
    area_name TEXT,
    area_code TEXT,
    median_earnings DOUBLE PRECISION,
    median_cv DOUBLE PRECISION,
    median_status TEXT,
    mean_earnings DOUBLE PRECISION,
    mean_cv DOUBLE PRECISION,
    mean_status TEXT
);