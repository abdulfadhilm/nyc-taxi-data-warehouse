SELECT
    dates.date_key,
    dates.date_day,
    dates.year,
    dates.month,
    dates.month_name,
    dates.day_name,
    dates.is_weekend,

    COUNT(*) AS trip_count,

    ROUND(SUM(trips.fare_amount), 2) AS total_fares,
    ROUND(SUM(trips.total_amount), 2) AS total_trip_amount,
    ROUND(SUM(trips.tip_amount), 2) AS total_tips,

    ROUND(AVG(trips.fare_amount), 2) AS average_fare,
    ROUND(AVG(trips.total_amount), 2) AS average_trip_amount,
    ROUND(AVG(trips.trip_distance), 2) AS average_trip_distance,

    ROUND(
        AVG(trips.trip_duration_seconds) / 60.0,
        2
    ) AS average_duration_minutes,

    ROUND(
        SUM(trips.tip_amount) / NULLIF(SUM(trips.fare_amount), 0),
        4
    ) AS tip_rate

FROM {{ ref('fact_taxi_trips') }} AS trips

INNER JOIN {{ ref('dim_date') }} AS dates
    ON trips.pickup_date_key = dates.date_key

GROUP BY
    dates.date_key,
    dates.date_day,
    dates.year,
    dates.month,
    dates.month_name,
    dates.day_name,
    dates.is_weekend