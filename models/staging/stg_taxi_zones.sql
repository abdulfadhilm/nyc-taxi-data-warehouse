SELECT
    CAST(LocationID AS INTEGER) AS location_id,
    CAST(Borough AS VARCHAR) AS borough,
    CAST(Zone AS VARCHAR) AS zone_name,
    CAST(service_zone AS VARCHAR) AS service_zone

FROM read_csv_auto(
    'data/raw/taxi_zone_lookup.csv',
    header = TRUE
)