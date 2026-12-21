SELECT
    md5(to_json(struct_pack(
        vendor_id := trips.vendor_id,
        pickup_datetime := trips.pickup_datetime,
        dropoff_datetime := trips.dropoff_datetime,
        passenger_count := trips.passenger_count,
        trip_distance := trips.trip_distance,
        rate_code_id := trips.rate_code_id,
        store_and_forward_flag := trips.store_and_forward_flag,
        pickup_location_id := trips.pickup_location_id,
        dropoff_location_id := trips.dropoff_location_id,
        payment_type := trips.payment_type,
        fare_amount := trips.fare_amount,
        extra_amount := trips.extra_amount,
        mta_tax := trips.mta_tax,
        tip_amount := trips.tip_amount,
        tolls_amount := trips.tolls_amount,
        improvement_surcharge := trips.improvement_surcharge,
        total_amount := trips.total_amount,
        congestion_surcharge := trips.congestion_surcharge,
        airport_fee := trips.airport_fee
    ))) AS trip_key,

    dates.date_key AS pickup_date_key,

    pickup_zone.zone_key AS pickup_zone_key,
    dropoff_zone.zone_key AS dropoff_zone_key,

    trips.vendor_id,
    trips.payment_type,
    trips.rate_code_id,
    trips.store_and_forward_flag,

    trips.pickup_datetime,
    trips.dropoff_datetime,
    trips.trip_duration_seconds,

    trips.passenger_count,
    trips.trip_distance,

    trips.fare_amount,
    trips.extra_amount,
    trips.mta_tax,
    trips.tip_amount,
    trips.tolls_amount,
    trips.improvement_surcharge,
    trips.total_amount,
    trips.congestion_surcharge,
    trips.airport_fee

FROM {{ ref('int_taxi_trips') }} AS trips

INNER JOIN {{ ref('dim_date') }} AS dates
    ON trips.pickup_date = dates.date_day

INNER JOIN {{ ref('dim_taxi_zone') }} AS pickup_zone
    ON trips.pickup_location_id = pickup_zone.location_id

INNER JOIN {{ ref('dim_taxi_zone') }} AS dropoff_zone
    ON trips.dropoff_location_id = dropoff_zone.location_id

WHERE trips.is_analytically_eligible