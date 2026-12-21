# Architecture

## Purpose

This document describes the implemented architecture of the NYC Taxi Data Warehouse project.

The system transforms NYC Yellow Taxi source files into tested analytical warehouse models and business-focused CSV reports.

## Architecture principles

- Local-first execution.
- Zero-cost software and infrastructure.
- Separation of raw, staging, intermediate and analytical layers.
- Explicit data-quality and eligibility rules.
- Reproducible transformations using dbt and SQL.
- Automated testing and execution history.

## Technology components

| Component | Responsibility |
|---|---|
| Python | Pipeline orchestration and analytics exports |
| DuckDB | Local analytical database |
| dbt Core | SQL transformation and model testing |
| dbt-duckdb | DuckDB integration for dbt |
| Pandas | Report data handling |
| pytest | Python automated tests |
| Ruff | Python linting and formatting |

## Data flow

### 1. Raw layer

The pipeline uses two source files:

- January 2024 Yellow Taxi trip records in Parquet format.
- Taxi zone lookup data in CSV format.

Raw source files remain separate from transformed warehouse models and are excluded from Git.

### 2. Staging layer

Staging models standardize source data:

- `stg_taxi_trips`
- `stg_taxi_zones`

These models are materialized as DuckDB views.

### 3. Intermediate layer

`int_taxi_trips` applies analytical eligibility rules and exposes quality flags and exclusion reasons.

It separates source anomalies from the records accepted into the analytical fact table.

### 4. Warehouse layer

The dimensional warehouse contains:

- `dim_date`: calendar attributes for the analysis period.
- `dim_taxi_zone`: taxi zone identifiers, names and boroughs.
- `fact_taxi_trips`: analytically eligible trip records.

Trip keys are deterministic hashes derived from source trip fields.

### 5. Analytics mart

`mart_daily_trips` aggregates daily trip activity and financial measures for reporting.

### 6. SQL analytics and exports

Four standalone SQL analyses produce:

- Borough performance grouped by pickup-zone borough.
- Payment type analysis.
- Hourly demand.
- Vendor comparison grouped by source taxi technology vendor ID.

The borough analysis uses the pickup-zone borough, not the destination borough. The vendor analysis compares trip volume and reported fare, gross trip amount and tip aggregates by source vendor ID; it does not measure vendor service quality or operational efficiency.

The Python analytics runner exports these results as CSV files and reconciles report trip counts against the fact table.

## Pipeline orchestration

`scripts/run_pipeline.py` coordinates two stages:

1. dbt build.
2. Analytics export.

The runner records stage status, timestamps, duration and exit codes. A failed required stage stops subsequent execution.

## Observability

Execution history is stored locally:

- `reports/pipeline_runs.json`: latest execution.
- `reports/pipeline_runs.jsonl`: append-only execution history.

These are runtime outputs, not a centralized monitoring service.

## Execution boundary

The implemented warehouse runs locally using DuckDB. Google BigQuery is not part of the executed pipeline. No cloud deployment or production cloud integration is claimed.

## Reliability considerations

- dbt tests validate model constraints and relationships.
- Singular SQL tests verify fact quality and reconciliation.
- Python tests cover pipeline failure handling and report export behavior.
- Analytics exports are checked against the fact-table record count.
- Raw source data is kept separate from generated warehouse outputs.

## Current limitations

- The implemented analysis covers January 2024 only.
- The pipeline uses full dbt builds rather than incremental processing.
- The warehouse is designed for local analytical workloads.
- Run history is stored on the local machine.
- Independent CI execution with synthetic source fixtures is future work.