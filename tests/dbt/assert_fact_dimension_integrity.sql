SELECT
    trips.trip_key,
    trips.pickup_date_key,
    trips.pickup_zone_key,
    trips.dropoff_zone_key
FROM {{ ref('fact_taxi_trips') }} AS trips

LEFT JOIN {{ ref('dim_date') }} AS dates
    ON trips.pickup_date_key = dates.date_key

LEFT JOIN {{ ref('dim_taxi_zone') }} AS pickup_zone
    ON trips.pickup_zone_key = pickup_zone.zone_key

LEFT JOIN {{ ref('dim_taxi_zone') }} AS dropoff_zone
    ON trips.dropoff_zone_key = dropoff_zone.zone_key

WHERE
    dates.date_key IS NULL
    OR pickup_zone.zone_key IS NULL
    OR dropoff_zone.zone_key IS NULL
