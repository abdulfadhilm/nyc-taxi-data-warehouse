SELECT
    location_id AS zone_key,
    location_id,
    borough,
    zone_name,
    service_zone

FROM {{ ref('stg_taxi_zones') }}