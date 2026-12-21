SELECT
    CAST(VendorID AS INTEGER) AS vendor_id,
    CAST(tpep_pickup_datetime AS TIMESTAMP) AS pickup_datetime,
    CAST(tpep_dropoff_datetime AS TIMESTAMP) AS dropoff_datetime,
    CAST(passenger_count AS INTEGER) AS passenger_count,
    CAST(trip_distance AS DECIMAL(12, 3)) AS trip_distance,
    CAST(RatecodeID AS INTEGER) AS rate_code_id,
    CAST(store_and_fwd_flag AS VARCHAR) AS store_and_forward_flag,
    CAST(PULocationID AS INTEGER) AS pickup_location_id,
    CAST(DOLocationID AS INTEGER) AS dropoff_location_id,
    CAST(payment_type AS INTEGER) AS payment_type,
    CAST(fare_amount AS DECIMAL(12, 2)) AS fare_amount,
    CAST(extra AS DECIMAL(12, 2)) AS extra_amount,
    CAST(mta_tax AS DECIMAL(12, 2)) AS mta_tax,
    CAST(tip_amount AS DECIMAL(12, 2)) AS tip_amount,
    CAST(tolls_amount AS DECIMAL(12, 2)) AS tolls_amount,
    CAST(improvement_surcharge AS DECIMAL(12, 2)) AS improvement_surcharge,
    CAST(total_amount AS DECIMAL(12, 2)) AS total_amount,
    CAST(congestion_surcharge AS DECIMAL(12, 2)) AS congestion_surcharge,
    CAST(Airport_fee AS DECIMAL(12, 2)) AS airport_fee,

    CAST(tpep_pickup_datetime AS DATE) AS pickup_date,

    date_diff(
        'second',
        tpep_pickup_datetime,
        tpep_dropoff_datetime
    ) AS trip_duration_seconds,

    (
        tpep_pickup_datetime >= TIMESTAMP '2024-01-01'
        AND tpep_pickup_datetime < TIMESTAMP '2024-02-01'
    ) AS is_january_pickup,

    (
        tpep_pickup_datetime IS NULL
        OR tpep_dropoff_datetime IS NULL
    ) AS has_missing_timestamp,

    (
        tpep_dropoff_datetime < tpep_pickup_datetime
    ) AS has_negative_duration,

    (
        trip_distance <= 0
        OR fare_amount <= 0
        OR total_amount <= 0
    ) AS has_nonpositive_trip_metric,

    (passenger_count IS NULL) AS has_missing_passenger_count,

    (passenger_count <= 0) AS has_nonpositive_passenger_count,

    (payment_type = 0) AS has_unknown_payment_type

FROM read_parquet(
    'data/raw/yellow_tripdata_2024-01.parquet'
)