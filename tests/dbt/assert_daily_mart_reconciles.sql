WITH fact_daily AS (
    SELECT
        dates.date_key,
        COUNT(*) AS trip_count,
        ROUND(SUM(trips.fare_amount), 2) AS total_fares,
        ROUND(SUM(trips.total_amount), 2) AS total_trip_amount,
        ROUND(SUM(trips.tip_amount), 2) AS total_tips
    FROM {{ ref('fact_taxi_trips') }} AS trips
    INNER JOIN {{ ref('dim_date') }} AS dates
        ON trips.pickup_date_key = dates.date_key
    GROUP BY dates.date_key
),

mart_daily AS (
    SELECT
        date_key,
        trip_count,
        total_fares,
        total_trip_amount,
        total_tips
    FROM {{ ref('mart_daily_trips') }}
)

SELECT
    COALESCE(fact_daily.date_key, mart_daily.date_key) AS date_key
FROM fact_daily
FULL OUTER JOIN mart_daily
    ON fact_daily.date_key = mart_daily.date_key
WHERE
    fact_daily.date_key IS NULL
    OR mart_daily.date_key IS NULL
    OR fact_daily.trip_count <> mart_daily.trip_count
    OR fact_daily.total_fares <> mart_daily.total_fares
    OR fact_daily.total_trip_amount <> mart_daily.total_trip_amount
    OR fact_daily.total_tips <> mart_daily.total_tips
