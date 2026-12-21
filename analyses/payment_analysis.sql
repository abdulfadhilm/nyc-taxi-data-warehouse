SELECT
    payment_type,
    CASE payment_type
        WHEN 0 THEN 'Unknown or unspecified'
        WHEN 1 THEN 'Credit card'
        WHEN 2 THEN 'Cash'
        WHEN 3 THEN 'No charge'
        WHEN 4 THEN 'Dispute'
        ELSE 'Other or unclassified'
    END AS payment_category,
    COUNT(*) AS trip_count,
    ROUND(SUM(fare_amount), 2) AS total_fares,
    ROUND(SUM(total_amount), 2) AS total_trip_amount,
    ROUND(SUM(tip_amount), 2) AS total_tips,
    ROUND(AVG(total_amount), 2) AS average_trip_amount
FROM fact_taxi_trips
GROUP BY payment_type
ORDER BY trip_count DESC