# NYC Taxi Data Warehouse

A local analytical data warehouse built with Python, DuckDB, dbt and SQL using January 2024 NYC Yellow Taxi trip data.

The pipeline validates and transforms trip records, builds fact and dimension tables, and generates daily summaries and business reports.

## Architecture

    NYC TLC Dataset
          |
          v
       Raw Data
          |
          v
     Staging Models
          |
          v
    Intermediate Model
          |
          v
    Fact and Dimensions
          |
          v
       Daily Mart
          |
          v
      SQL Analytics
          |
          v
       CSV Reports

Python coordinates pipeline execution and report generation. dbt builds and tests the warehouse models, while DuckDB stores the analytical data.

See [Architecture](docs/architecture.md) for the detailed design and execution flow.

## Technology

- Python - Runs the data pipeline and exports reports.
- DuckDB - Stores and queries the analytical warehouse.
- dbt Core and dbt-duckdb - Build and test warehouse models.
- SQL - Transforms data and performs analytical queries.
- Pandas - Handles analytical results and report data.

## Dataset

The project uses January 2024 Yellow Taxi trip records and the taxi zone lookup published by the New York City Taxi and Limousine Commission.

- [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
- [January 2024 Yellow Taxi Records](https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet)
- [Taxi Zone Lookup](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv)

Download both files and place them in `data/raw/`:

    data/raw/
    +-- yellow_tripdata_2024-01.parquet
    +-- taxi_zone_lookup.csv

Raw source files and the local DuckDB database are excluded from Git.

## Warehouse Models

The dbt project contains seven models:

| Layer | Models |
|---|---|
| Staging | `stg_taxi_trips`, `stg_taxi_zones` |
| Intermediate | `int_taxi_trips` |
| Dimensions | `dim_date`, `dim_taxi_zone` |
| Fact | `fact_taxi_trips` |
| Daily Mart | `mart_daily_trips` |

The fact table contains analytically eligible trips. The daily mart aggregates trip activity and financial measures by pickup date.

See the [Data Dictionary](docs/data-dictionary.md) for model columns, data types and relationships.

## Data Quality

The pipeline applies eligibility rules to identify records suitable for analytical reporting. The intermediate model retains exclusion reasons, while the fact table contains eligible trips.

See [Data Quality and Validation](docs/data-quality.md) for validation rules, source findings and reconciliation details.

## Results

Verified results from the January 2024 dataset:

| Metric | Result |
|---|---:|
| Source trip records | 2,964,624 |
| Eligible trips | 2,869,585 |
| Excluded trips | 95,039 |
| Date dimension records | 31 |
| Taxi zone records | 265 |
| Fact table records | 2,869,585 |
| Daily mart records | 31 |
| Warehouse models | 7 |
| dbt data tests passed | 39 |
| Python tests passed | 12 |
| SQL analyses | 4 |
| CSV reports | 4 |

The fact table contains exactly the eligible records identified by the intermediate model. The daily mart totals reconcile with the fact table.

## Reports

The pipeline generates four CSV reports in `reports/`:

| Report | Description |
|---|---|
| `borough_performance.csv` | Trips and reported amounts by pickup borough |
| `payment_analysis.csv` | Trips and totals by payment category |
| `hourly_demand.csv` | Trip activity by pickup hour |
| `vendor_performance.csv` | Trips and reported amounts by vendor ID |

Before exporting, the analytics process checks report trip counts and financial totals against the fact table.

`total_amount` represents the source-reported gross trip amount, not company profit or accounting revenue. Monetary values are in USD.

## Project Structure

    nyc-taxi-data-warehouse/
    +-- analyses/
    +-- data/
    |   +-- raw/
    |   +-- processed/
    +-- docs/
    +-- models/
    |   +-- staging/
    |   +-- intermediate/
    |   +-- marts/
    +-- reports/
    +-- scripts/
    |   +-- run_analytics.py
    |   +-- run_pipeline.py
    +-- tests/
    +-- .github/
    |   +-- workflows/
    +-- .gitignore
    +-- dbt_project.yml
    +-- pyproject.toml
    +-- requirements.txt
    +-- requirements-dev.txt
    +-- README.md

## Getting Started

### Requirements

- Python 3.13
- Git

### 1. Clone the repository

    git clone https://github.com/abdulfadhilm/nyc-taxi-data-warehouse.git
    cd nyc-taxi-data-warehouse

### 2. Create a virtual environment and install dependencies

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt

### 3. Prepare the dataset

Download the two files linked in the Dataset section and place them in `data/raw/`.

### 4. Configure dbt

Create `%USERPROFILE%\.dbt\profiles.yml` with the following configuration. Replace the database path with the absolute path to your repository's `data/warehouse.duckdb` file. Use forward slashes in the path.

    nyc_taxi_data_warehouse:
      target: dev
      outputs:
        dev:
          type: duckdb
          path: "C:/path/to/nyc-taxi-data-warehouse/data/warehouse.duckdb"
          schema: main
          threads: 4

Check the connection:

    .\.venv\Scripts\dbt.exe debug

### 5. Run the pipeline

From the repository root:

    .\.venv\Scripts\python.exe .\scripts\run_pipeline.py

The pipeline builds the warehouse models, runs the dbt data tests and generates the analytical reports.

## Validation

    .\.venv\Scripts\python.exe -m pytest -v
    .\.venv\Scripts\dbt.exe test
    .\.venv\Scripts\ruff.exe check scripts tests
    .\.venv\Scripts\ruff.exe format --check scripts tests
    .\.venv\Scripts\dbt.exe parse

## Documentation

- [Architecture](docs/architecture.md) - Warehouse design, model layers and execution flow.
- [Data Dictionary](docs/data-dictionary.md) - Model columns, data types and relationships.
- [Data Quality and Validation](docs/data-quality.md) - Source findings, eligibility rules and validation results.

## License

This project is licensed under the [MIT License](LICENSE).
