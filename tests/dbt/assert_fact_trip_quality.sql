SELECT *
FROM {{ ref('fact_taxi_trips') }}
WHERE
    trip_key IS NULL
    OR pickup_date_key IS NULL
    OR pickup_zone_key IS NULL
    OR dropoff_zone_key IS NULL
    OR trip_duration_seconds <= 0
    OR trip_distance <= 0
    OR fare_amount <= 0
    OR total_amount <= 0
