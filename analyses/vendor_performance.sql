SELECT
    vendor_id,
    COUNT(*) AS trip_count,
    ROUND(SUM(fare_amount), 2) AS total_fares,
    ROUND(SUM(total_amount), 2) AS total_trip_amount,
    ROUND(SUM(tip_amount), 2) AS total_tips,
    ROUND(AVG(total_amount), 2) AS average_trip_amount,
    ROUND(AVG(trip_distance), 2) AS average_trip_distance
FROM fact_taxi_trips
GROUP BY vendor_id
ORDER BY total_trip_amount DESC