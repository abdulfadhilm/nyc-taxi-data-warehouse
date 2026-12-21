SELECT
    *,

    (
        is_january_pickup
        AND NOT has_missing_timestamp
        AND NOT has_negative_duration
        AND trip_duration_seconds > 0
        AND trip_distance > 0
        AND fare_amount > 0
        AND total_amount > 0
        AND pickup_location_id IS NOT NULL
        AND dropoff_location_id IS NOT NULL
    ) AS is_analytically_eligible,

    NULLIF(
        concat_ws(
            '; ',
            CASE WHEN NOT is_january_pickup
                THEN 'pickup_outside_january' END,
            CASE WHEN has_missing_timestamp
                THEN 'missing_timestamp' END,
            CASE WHEN has_negative_duration
                THEN 'negative_duration' END,
            CASE WHEN trip_duration_seconds = 0
                THEN 'zero_duration' END,
            CASE WHEN trip_distance <= 0
                THEN 'nonpositive_distance' END,
            CASE WHEN fare_amount <= 0
                THEN 'nonpositive_fare' END,
            CASE WHEN total_amount <= 0
                THEN 'nonpositive_total' END,
            CASE WHEN pickup_location_id IS NULL
                THEN 'missing_pickup_location' END,
            CASE WHEN dropoff_location_id IS NULL
                THEN 'missing_dropoff_location' END
        ),
        ''
    ) AS exclusion_reasons

FROM {{ ref('stg_taxi_trips') }}