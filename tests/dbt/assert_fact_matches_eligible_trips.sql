WITH eligible AS (
    SELECT COUNT(*) AS row_count
    FROM {{ ref('int_taxi_trips') }}
    WHERE is_analytically_eligible
),

fact AS (
    SELECT COUNT(*) AS row_count
    FROM {{ ref('fact_taxi_trips') }}
)

SELECT
    eligible.row_count AS eligible_count,
    fact.row_count AS fact_count
FROM eligible
CROSS JOIN fact
WHERE eligible.row_count <> fact.row_count
