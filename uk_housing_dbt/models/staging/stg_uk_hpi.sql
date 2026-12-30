SELECT
    reference_date,
    area_code,
    area_name,
    price_index,
    observation_status
FROM {{ source('housing_staging', 'stg_uk_hpi') }}    