SELECT
    zones.borough,
    COUNT(*) AS trip_count,
    ROUND(SUM(trips.fare_amount), 2) AS total_fares,
    ROUND(SUM(trips.total_amount), 2) AS total_trip_amount,
    ROUND(SUM(trips.tip_amount), 2) AS total_tips,
    ROUND(AVG(trips.total_amount), 2) AS average_trip_amount,
    ROUND(AVG(trips.trip_distance), 2) AS average_trip_distance
FROM fact_taxi_trips AS trips
INNER JOIN dim_taxi_zone AS zones
    ON trips.pickup_zone_key = zones.zone_key
GROUP BY zones.borough
ORDER BY total_trip_amount DESC