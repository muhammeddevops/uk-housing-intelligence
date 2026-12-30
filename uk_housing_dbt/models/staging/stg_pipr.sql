SELECT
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
FROM {{ source('housing_staging', 'stg_pipr')}}