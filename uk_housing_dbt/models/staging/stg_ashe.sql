SELECT
    area_name,
    area_code,
    median_earnings,
    median_cv,
    median_status,
    mean_earnings,
    mean_cv,
    mean_status
FROM {{ source('housing_staging', 'stg_ashe')}}