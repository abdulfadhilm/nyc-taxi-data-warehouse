SELECT
    CAST(STRFTIME(calendar_date, '%Y%m%d') AS INTEGER) AS date_key,
    CAST(calendar_date AS DATE) AS date_day,

    EXTRACT(YEAR FROM calendar_date)::INTEGER AS year,
    EXTRACT(QUARTER FROM calendar_date)::INTEGER AS quarter,
    EXTRACT(MONTH FROM calendar_date)::INTEGER AS month,
    EXTRACT(DAY FROM calendar_date)::INTEGER AS day_of_month,

    STRFTIME(calendar_date, '%B') AS month_name,
    STRFTIME(calendar_date, '%A') AS day_name,

    EXTRACT(DOW FROM calendar_date)::INTEGER AS day_of_week,
    EXTRACT(ISODOW FROM calendar_date)::INTEGER AS iso_day_of_week,

    EXTRACT(ISODOW FROM calendar_date) IN (6, 7) AS is_weekend

FROM generate_series(
    DATE '2024-01-01',
    DATE '2024-01-31',
    INTERVAL 1 DAY
) AS dates(calendar_date)