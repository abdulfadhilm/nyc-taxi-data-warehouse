# Data Dictionary

## Scope

This document describes the seven implemented dbt models in the NYC Taxi Data Warehouse project. Column names and physical data types are based on the local DuckDB schemas.

The source analysis covers January 2024 NYC Yellow Taxi records.

## Model overview

| Layer | Model | Materialization or purpose |
|---|---|---|
| Staging | stg_taxi_trips | Standardized trip source view |
| Staging | stg_taxi_zones | Standardized zone reference view |
| Intermediate | int_taxi_trips | Eligibility and exclusion classification view |
| Dimension | dim_date | Calendar dimension table |
| Dimension | dim_taxi_zone | Taxi zone dimension table |
| Fact | fact_taxi_trips | Eligible trip fact table |
| Mart | mart_daily_trips | Daily analytical summary table |

## 1. stg_taxi_trips

Standardizes the January 2024 trip Parquet source. It retains source records and adds derived dates, duration and data-quality flags.

| Column | DuckDB type | Description |
|---|---|---|
| vendor_id | INTEGER | Source taxi technology vendor identifier. |
| pickup_datetime | TIMESTAMP | Trip pickup timestamp. |
| dropoff_datetime | TIMESTAMP | Trip drop-off timestamp. |
| passenger_count | INTEGER | Reported passenger count; may be missing or nonpositive. |
| trip_distance | DECIMAL(12,3) | Reported trip distance in miles. |
| rate_code_id | INTEGER | Source rate-code identifier. |
| store_and_forward_flag | VARCHAR | Store-and-forward indicator from the source. |
| pickup_location_id | INTEGER | Source pickup taxi zone identifier. |
| dropoff_location_id | INTEGER | Source drop-off taxi zone identifier. |
| payment_type | INTEGER | Source payment type code. |
| fare_amount | DECIMAL(12,2) | Metered fare amount. |
| extra_amount | DECIMAL(12,2) | Additional fare amount recorded by the source. |
| mta_tax | DECIMAL(12,2) | MTA tax amount. |
| tip_amount | DECIMAL(12,2) | Recorded tip amount. |
| tolls_amount | DECIMAL(12,2) | Recorded toll amount. |
| improvement_surcharge | DECIMAL(12,2) | Improvement surcharge amount. |
| total_amount | DECIMAL(12,2) | Source-reported total trip amount. |
| congestion_surcharge | DECIMAL(12,2) | Congestion surcharge amount. |
| airport_fee | DECIMAL(12,2) | Airport fee amount. |
| pickup_date | DATE | Calendar date derived from pickup timestamp. |
| trip_duration_seconds | BIGINT | Difference between drop-off and pickup timestamps in seconds. |
| is_january_pickup | BOOLEAN | Whether pickup timestamp falls in January 2024. |
| has_missing_timestamp | BOOLEAN | Whether either trip timestamp is missing. |
| has_negative_duration | BOOLEAN | Whether drop-off precedes pickup. |
| has_nonpositive_trip_metric | BOOLEAN | Whether distance, fare or total amount is nonpositive. |
| has_missing_passenger_count | BOOLEAN | Whether passenger count is missing. |
| has_nonpositive_passenger_count | BOOLEAN | Whether passenger count is zero or negative. |
| has_unknown_payment_type | BOOLEAN | Whether payment type is zero. |

## 2. stg_taxi_zones

Standardizes the taxi zone lookup CSV.

| Column | DuckDB type | Description |
|---|---|---|
| location_id | INTEGER | Taxi zone identifier. |
| borough | VARCHAR | Borough associated with the taxi zone. |
| zone_name | VARCHAR | Taxi zone name. |
| service_zone | VARCHAR | Source service-zone classification. |

The location identifier is tested for uniqueness and non-null values.

## 3. int_taxi_trips

Retains all staging trip columns and adds analytical eligibility classification.

It inherits every column from stg_taxi_trips and adds:

| Column | DuckDB type | Description |
|---|---|---|
| is_analytically_eligible | BOOLEAN | Whether the trip satisfies all defined fact-table eligibility rules. |
| exclusion_reasons | VARCHAR | Semicolon-separated reasons explaining why a trip is excluded; null when no reason applies. |

Eligibility requires a January pickup, valid timestamps, positive duration, positive distance, positive fare, positive total amount and non-null pickup and drop-off location identifiers.

Missing passenger counts and payment type zero do not independently disqualify a trip.

## 4. dim_date

Calendar dimension generated for January 2024.

| Column | DuckDB type | Description |
|---|---|---|
| date_key | INTEGER | Date key formatted as YYYYMMDD. |
| date_day | DATE | Calendar date. |
| year | INTEGER | Calendar year. |
| quarter | INTEGER | Calendar quarter. |
| month | INTEGER | Numeric calendar month. |
| day_of_month | INTEGER | Day within the month. |
| month_name | VARCHAR | Full month name. |
| day_name | VARCHAR | Full weekday name. |
| day_of_week | INTEGER | DuckDB day-of-week value, Sunday-based. |
| iso_day_of_week | INTEGER | ISO weekday number, Monday = 1 and Sunday = 7. |
| is_weekend | BOOLEAN | True for Saturday and Sunday. |

Primary analytical key: date_key. The model contains 31 January 2024 dates.

## 5. dim_taxi_zone

Taxi zone dimension sourced from stg_taxi_zones.

| Column | DuckDB type | Description |
|---|---|---|
| zone_key | INTEGER | Dimension key derived from the source location identifier. |
| location_id | INTEGER | Original taxi zone identifier. |
| borough | VARCHAR | Borough name. |
| zone_name | VARCHAR | Taxi zone name. |
| service_zone | VARCHAR | Source service-zone classification. |

Both zone_key and location_id are tested for uniqueness and non-null values.

## 6. fact_taxi_trips

Contains one row per analytically eligible trip. It joins the intermediate model to the date and taxi zone dimensions.

| Column | DuckDB type | Description |
|---|---|---|
| trip_key | VARCHAR | Deterministic MD5 hash derived from the source trip fields. |
| pickup_date_key | INTEGER | Foreign key to dim_date.date_key. |
| pickup_zone_key | INTEGER | Foreign key to dim_taxi_zone.zone_key for pickup. |
| dropoff_zone_key | INTEGER | Foreign key to dim_taxi_zone.zone_key for drop-off. |
| vendor_id | INTEGER | Source vendor identifier. |
| payment_type | INTEGER | Source payment type code. |
| rate_code_id | INTEGER | Source rate-code identifier. |
| store_and_forward_flag | VARCHAR | Store-and-forward indicator. |
| pickup_datetime | TIMESTAMP | Trip pickup timestamp. |
| dropoff_datetime | TIMESTAMP | Trip drop-off timestamp. |
| trip_duration_seconds | BIGINT | Trip duration in seconds. |
| passenger_count | INTEGER | Reported passenger count; missing values are retained. |
| trip_distance | DECIMAL(12,3) | Trip distance in miles. |
| fare_amount | DECIMAL(12,2) | Metered fare amount. |
| extra_amount | DECIMAL(12,2) | Additional fare amount. |
| mta_tax | DECIMAL(12,2) | MTA tax amount. |
| tip_amount | DECIMAL(12,2) | Recorded tip amount. |
| tolls_amount | DECIMAL(12,2) | Recorded toll amount. |
| improvement_surcharge | DECIMAL(12,2) | Improvement surcharge amount. |
| total_amount | DECIMAL(12,2) | Source-reported total trip amount. |
| congestion_surcharge | DECIMAL(12,2) | Congestion surcharge amount. |
| airport_fee | DECIMAL(12,2) | Airport fee amount. |

The trip_key is tested for uniqueness and non-null values. Date and zone keys are tested against their corresponding dimensions.

## 7. mart_daily_trips

Aggregates eligible fact records by pickup date.

| Column | DuckDB type | Description |
|---|---|---|
| date_key | INTEGER | Date dimension key. |
| date_day | DATE | Calendar date. |
| year | INTEGER | Calendar year. |
| month | INTEGER | Numeric calendar month. |
| month_name | VARCHAR | Full month name. |
| day_name | VARCHAR | Full weekday name. |
| is_weekend | BOOLEAN | Whether the date is Saturday or Sunday. |
| trip_count | BIGINT | Number of eligible trips on the date. |
| total_fares | DECIMAL(38,2) | Sum of fare amounts. |
| total_trip_amount | DECIMAL(38,2) | Sum of source total_amount values; gross trip amount, not company accounting revenue. |
| total_tips | DECIMAL(38,2) | Sum of recorded tips. |
| average_fare | DOUBLE | Average fare amount per trip. |
| average_trip_amount | DOUBLE | Average source total_amount per trip. |
| average_trip_distance | DOUBLE | Average trip distance in miles. |
| average_duration_minutes | DOUBLE | Average trip duration in minutes. |
| tip_rate | DOUBLE | Total tips divided by total fares. |

The date_key and date_day are tested for uniqueness and non-null values. The daily mart is reconciled against the fact table.

## Relationships

| From model | Column | To model | Column |
|---|---|---|---|
| fact_taxi_trips | pickup_date_key | dim_date | date_key |
| fact_taxi_trips | pickup_zone_key | dim_taxi_zone | zone_key |
| fact_taxi_trips | dropoff_zone_key | dim_taxi_zone | zone_key |
| mart_daily_trips | date_key | dim_date | date_key |

## Measurement and interpretation notes

- Monetary columns retain the source dataset currency; the project does not perform currency conversion.
- Trip distance is measured in miles.
- Trip duration is measured in seconds in the fact table and minutes in the daily mart average.
- total_amount is a source trip total, not company profit or accounting net revenue.
- tip_rate is calculated as total tips divided by total fares.
- Null passenger counts and unknown payment codes are retained in eligible trips when other eligibility conditions are satisfied.

## Schema maintenance

This dictionary reflects the local DuckDB schema inspected during project development. Update it whenever a model changes its columns, types, keys or business definitions.