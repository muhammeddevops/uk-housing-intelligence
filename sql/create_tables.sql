CREATE TABLE IF NOT EXISTS housing_market (
    reference_date DATE NOT NULL,
    area_code TEXT NOT NULL,
    area_name TEXT NOT NULL,
    house_price_index DOUBLE PRECISION,
    house_price_status TEXT,
    rental_price_index DOUBLE PRECISION,
    rental_price DOUBLE PRECISION,
    rental_index_status TEXT,
    rental_price_status TEXT,
    monthly_rent_change DOUBLE PRECISION,
    annual_rent_change DOUBLE PRECISION,
    monthly_rent_change_status TEXT,
    annual_rent_change_status TEXT,

    PRIMARY KEY (reference_date, area_code)
);



CREATE TABLE IF NOT EXISTS rental_affordability (
    area_code TEXT PRIMARY KEY,
    area_name TEXT NOT NULL,
    rental_reference_date DATE,
    median_weekly_earnings DOUBLE PRECISION,
    median_monthly_earnings DOUBLE PRECISION,
    monthly_rent DOUBLE PRECISION,
    annual_rent DOUBLE PRECISION,
    rent_to_earnings_ratio DOUBLE PRECISION
)