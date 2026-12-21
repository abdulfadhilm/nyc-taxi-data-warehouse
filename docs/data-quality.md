# Data Quality and Validation

## 1. Purpose

This document records the source-data quality checks, analytical eligibility rules, validation results and reconciliation controls implemented in the NYC Taxi Data Warehouse project.

The analysis uses the NYC Yellow Taxi January 2024 Parquet dataset and the official taxi zone lookup CSV.

## 2. Source dataset profile

| Measure | Observed result |
|---|---:|
| Source trip records | 2,964,624 |
| Taxi zone lookup records | 265 |
| Unique taxi zone identifiers | 265 |
| Exact duplicate groups | 0 |
| Extra duplicate rows | 0 |

The source trip file contains 19 fields. The staging model standardizes these fields and derives additional quality indicators.

## 3. Source-data quality findings

The following checks were performed against the source trip records.

| Quality check | Records affected |
|---|---:|
| Pickup outside January 2024 | 18 |
| Drop-off before pickup | 56 |
| Missing pickup timestamps | 0 |
| Missing drop-off timestamps | 0 |
| Nonpositive trip distance | 60,371 |
| Nonpositive fare amount | 38,341 |
| Nonpositive total amount | 35,920 |
| Missing passenger count | 140,162 |
| Zero or negative passenger count | 31,465 |
| Unknown payment type (code 0) | 140,162 |

These checks can overlap. A single source record may violate more than one condition. Do not add the individual counts to estimate the number of affected records.

## 4. Additional source observations

- All 140,162 records with payment type 0 also have a missing passenger count.
- Nonpositive trip metrics affect 94,910 records when counting records with at least one nonpositive distance, fare or total amount.
- Of those records, 37,568 have at least one negative trip metric.
- 3,688 records have all three of those metrics nonpositive.
- The source contains 18 pickup timestamps outside the January reporting period.
- All observed pickup and drop-off location identifiers match the taxi zone lookup.
- No exact duplicate trip groups were detected in the source check.

## 5. Analytical eligibility rules

A source trip is eligible for the fact table when all the following conditions hold:

1. Pickup timestamp falls within January 2024.
2. Pickup and drop-off timestamps are present.
3. Drop-off does not precede pickup.
4. Trip duration is greater than zero.
5. Trip distance is greater than zero.
6. Fare amount is greater than zero.
7. Total amount is greater than zero.
8. Pickup location identifier is present.
9. Drop-off location identifier is present.

The intermediate model records eligibility in is_analytically_eligible and records applicable reasons in exclusion_reasons.

## 6. Records intentionally retained

Missing passenger counts and payment type 0 are quality issues, but they are not independent fact-table exclusion criteria.

These records remain eligible when they satisfy the other analytical rules. This avoids silently discarding otherwise usable trip and financial information.

The fact table therefore preserves these source limitations for downstream users to interpret appropriately.

## 7. Eligibility reconciliation

| Measure | Records |
|---|---:|
| Source trips | 2,964,624 |
| Analytically eligible trips | 2,869,585 |
| Excluded trips | 95,039 |
| Records with unknown eligibility | 0 |
| Fact table records | 2,869,585 |

The fact table count matches the intermediate model eligible-record count.

## 8. Exclusion reason counts

| Exclusion reason | Records flagged |
|---|---:|
| Nonpositive trip distance | 60,371 |
| Nonpositive fare amount | 38,341 |
| Nonpositive total amount | 35,920 |
| Zero duration | 814 |
| Negative duration | 56 |
| Pickup outside January | 18 |

Exclusion reasons are not mutually exclusive. A trip may be flagged for multiple reasons, so these counts must not be summed to reproduce the total excluded-record count.

## 9. Dimension and fact integrity

The implemented validation suite checks:

- Required staging timestamps and pickup dates are not null.
- Taxi zone identifiers are unique and not null.
- Date dimension keys and dates are unique and not null.
- Taxi zone dimension keys and identifiers are unique and not null.
- Fact trip keys are unique and not null.
- Fact measures satisfy the implemented positive-value rules.
- Fact date and zone keys resolve to their corresponding dimensions.
- Fact row counts match analytically eligible intermediate records.
- Daily mart totals reconcile with the underlying fact table.

The independent fact-table integrity check observed 2,869,585 rows, 2,869,585 unique trip keys, zero duplicate keys and zero null trip keys.

## 10. Daily mart reconciliation

The daily mart contains 31 date-level records covering January 1 through January 31, 2024.

The following measures reconcile between the fact table and daily mart:

| Measure | Reconciliation result |
|---|---|
| Trip count | Exact match |
| Total fares | Exact match |
| Total trip amount | Exact match |
| Total tips | Exact match |

The daily mart is therefore consistent with the eligible fact records for the measured aggregates.

## 11. Data quality tests

The dbt project contains 39 data tests, including schema-level tests and singular SQL assertions.

The latest recorded dbt build completed with:

- 7 models successful.
- 39 data tests successful.
- 0 warnings.
- 0 errors.
- 0 skipped operations.

The separate Python test suite contains 12 tests covering pipeline execution, failure handling, run history and analytics exports.

## 12. Interpretation limitations

- The source contains records with missing passenger counts and unknown payment codes.
- The project does not infer or invent missing passenger counts or payment classifications.
- Exclusion counts overlap and are not additive.
- The analysis covers January 2024 only; it does not establish annual or long-term trends.
- Positive-value eligibility rules are analytical choices for this project, not claims that every excluded source record is invalid for every possible use.
- total_amount is the source-reported gross trip amount, not company profit or accounting net revenue.
- Taxi zone mapping confirms identifier coverage, not the real-world accuracy of every source trip.

## 13. Reproducibility

Run the complete local pipeline from the repository root:

```powershell
python scripts/run_pipeline.py
```

Run dbt tests independently:

```powershell
.\.venv\Scripts\dbt.exe test
```

Run Python tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The raw source files are local inputs and are not intended to be committed to the public repository.