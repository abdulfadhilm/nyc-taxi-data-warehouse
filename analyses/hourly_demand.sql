SELECT
    EXTRACT(HOUR FROM pickup_datetime)::INTEGER AS pickup_hour,
    COUNT(*) AS trip_count,
    ROUND(SUM(total_amount), 2) AS total_trip_amount,
    ROUND(AVG(total_amount), 2) AS average_trip_amount,
    ROUND(AVG(trip_distance), 2) AS average_trip_distance
FROM fact_taxi_trips
GROUP BY pickup_hour
ORDER BY pickup_hour