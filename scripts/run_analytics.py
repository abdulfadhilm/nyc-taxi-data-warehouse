from math import isclose
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data" / "warehouse.duckdb"
ANALYSES = ROOT / "analyses"
REPORTS = ROOT / "reports"

QUERIES = {
    "borough_performance": "borough_performance.sql",
    "payment_analysis": "payment_analysis.sql",
    "hourly_demand": "hourly_demand.sql",
    "vendor_performance": "vendor_performance.sql",
}

FINANCIAL_COLUMNS = (
    "total_fares",
    "total_trip_amount",
    "total_tips",
)


def validate_report(report_name, result, expected_totals):
    if "trip_count" in result.columns:
        actual_count = int(result["trip_count"].sum())

        if actual_count != expected_totals["trip_count"]:
            raise ValueError(
                f"{report_name}: expected {expected_totals['trip_count']} trips, "
                f"received {actual_count}"
            )

    tolerance = max(0.01, len(result) * 0.005 + 0.005)

    for report_column in FINANCIAL_COLUMNS:
        if report_column not in result.columns:
            continue

        actual_total = float(result[report_column].sum())
        expected_total = expected_totals[report_column]

        if not isclose(
            actual_total,
            expected_total,
            rel_tol=0.0,
            abs_tol=tolerance,
        ):
            raise ValueError(
                f"{report_name}: {report_column} mismatch. "
                f"Expected {expected_total:.2f}, received {actual_total:.2f} "
                f"(tolerance: {tolerance:.3f})"
            )


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect(str(DATABASE), read_only=True)
    temporary_paths = []

    try:
        totals = connection.execute(
            """
            SELECT
                COUNT(*) AS trip_count,
                COALESCE(SUM(fare_amount), 0) AS total_fares,
                COALESCE(SUM(total_amount), 0) AS total_trip_amount,
                COALESCE(SUM(tip_amount), 0) AS total_tips
            FROM fact_taxi_trips
            """
        ).fetchone()

        expected_totals = dict(
            zip(
                (
                    "trip_count",
                    "total_fares",
                    "total_trip_amount",
                    "total_tips",
                ),
                totals,
                strict=True,
            )
        )
        expected_totals["trip_count"] = int(expected_totals["trip_count"])

        results = {}

        # Execute and validate every query before writing any final report.
        for report_name, filename in QUERIES.items():
            query_path = ANALYSES / filename
            query = query_path.read_text(encoding="utf-8")
            result = connection.execute(query).df()

            validate_report(report_name, result, expected_totals)
            results[report_name] = result

        # Write every report to a temporary file before replacing final files.
        for report_name, result in results.items():
            output_path = REPORTS / f"{report_name}.csv"
            temporary_path = output_path.with_name(f".{output_path.name}.tmp")

            result.to_csv(temporary_path, index=False)
            temporary_paths.append(temporary_path)

        # Replace final reports only after all queries, validations and writes succeed.
        for report_name in results:
            output_path = REPORTS / f"{report_name}.csv"
            temporary_path = output_path.with_name(f".{output_path.name}.tmp")
            temporary_path.replace(output_path)

            print(f"Created {output_path.name}: {len(results[report_name])} rows")

        print(f"\nFact table reference count: {expected_totals['trip_count']}")
        print("Financial reconciliation: passed")
        print("All analytics exports completed successfully.")

    finally:
        connection.close()

        for temporary_path in temporary_paths:
            temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
