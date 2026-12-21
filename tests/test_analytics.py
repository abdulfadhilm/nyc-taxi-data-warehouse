import duckdb
import pandas as pd
import pytest

import scripts.run_analytics as analytics


def configure_analytics(
    monkeypatch,
    tmp_path,
    mismatch=False,
    financial_mismatch=False,
    query_failure=False,
):
    database = tmp_path / "warehouse.duckdb"
    analyses = tmp_path / "analyses"
    reports = tmp_path / "reports"

    analyses.mkdir()

    connection = duckdb.connect(str(database))

    try:
        connection.execute(
            """
            CREATE TABLE fact_taxi_trips AS
            SELECT *
            FROM (
                VALUES
                    (1, 10.0, 15.0, 2.0),
                    (2, 20.0, 25.0, 3.0),
                    (3, 30.0, 35.0, 4.0)
            ) AS trips(trip_id, fare_amount, total_amount, tip_amount)
            """
        )
    finally:
        connection.close()

    for report_name, filename in analytics.QUERIES.items():
        query = """
            SELECT
                COUNT(*) AS trip_count,
                SUM(fare_amount) AS total_fares,
                SUM(total_amount) AS total_trip_amount,
                SUM(tip_amount) AS total_tips
            FROM fact_taxi_trips
        """

        if mismatch and report_name == "borough_performance":
            query = query.replace(
                "COUNT(*) AS trip_count",
                "COUNT(*) + 1 AS trip_count",
            )

        if financial_mismatch and report_name == "borough_performance":
            query = query.replace(
                "SUM(fare_amount) AS total_fares",
                "SUM(fare_amount) + 1 AS total_fares",
            )

        if query_failure and report_name == "payment_analysis":
            query = "SELECT * FROM missing_analytics_table"

        (analyses / filename).write_text(query, encoding="utf-8")

    monkeypatch.setattr(analytics, "DATABASE", database)
    monkeypatch.setattr(analytics, "ANALYSES", analyses)
    monkeypatch.setattr(analytics, "REPORTS", reports)

    return reports


def seed_existing_reports(reports):
    reports.mkdir(parents=True, exist_ok=True)

    for report_name in analytics.QUERIES:
        (reports / f"{report_name}.csv").write_text(
            "previous report content\n",
            encoding="utf-8",
        )


def assert_existing_reports_unchanged(reports):
    for report_name in analytics.QUERIES:
        output = reports / f"{report_name}.csv"

        assert output.read_text(encoding="utf-8") == ("previous report content\n")


def test_analytics_exports_all_reports(monkeypatch, tmp_path):
    reports = configure_analytics(monkeypatch, tmp_path)

    analytics.main()

    for report_name in analytics.QUERIES:
        output = reports / f"{report_name}.csv"

        assert output.is_file()

        result = pd.read_csv(output)

        assert int(result["trip_count"].sum()) == 3
        assert result["total_fares"].sum() == pytest.approx(60.0)
        assert result["total_trip_amount"].sum() == pytest.approx(75.0)
        assert result["total_tips"].sum() == pytest.approx(9.0)


def test_analytics_rejects_trip_count_mismatch(monkeypatch, tmp_path):
    reports = configure_analytics(
        monkeypatch,
        tmp_path,
        mismatch=True,
    )

    with pytest.raises(ValueError, match="expected 3 trips, received 4"):
        analytics.main()

    assert not (reports / "borough_performance.csv").exists()


def test_analytics_rejects_financial_mismatch(monkeypatch, tmp_path):
    reports = configure_analytics(
        monkeypatch,
        tmp_path,
        financial_mismatch=True,
    )

    with pytest.raises(ValueError, match="total_fares mismatch"):
        analytics.main()

    assert not (reports / "borough_performance.csv").exists()


def test_trip_count_failure_preserves_existing_reports(monkeypatch, tmp_path):
    reports = configure_analytics(
        monkeypatch,
        tmp_path,
        mismatch=True,
    )
    seed_existing_reports(reports)

    with pytest.raises(ValueError, match="expected 3 trips, received 4"):
        analytics.main()

    assert_existing_reports_unchanged(reports)


def test_query_failure_preserves_existing_reports(monkeypatch, tmp_path):
    reports = configure_analytics(
        monkeypatch,
        tmp_path,
        query_failure=True,
    )
    seed_existing_reports(reports)

    with pytest.raises(duckdb.Error):
        analytics.main()

    assert_existing_reports_unchanged(reports)


def test_analytics_detects_missing_database(monkeypatch, tmp_path):
    missing_database = tmp_path / "missing.duckdb"
    analyses = tmp_path / "analyses"
    reports = tmp_path / "reports"

    analyses.mkdir()

    monkeypatch.setattr(analytics, "DATABASE", missing_database)
    monkeypatch.setattr(analytics, "ANALYSES", analyses)
    monkeypatch.setattr(analytics, "REPORTS", reports)

    with pytest.raises(duckdb.Error):
        analytics.main()
