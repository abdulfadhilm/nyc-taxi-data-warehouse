import json
from types import SimpleNamespace

import pytest

import scripts.run_pipeline as pipeline


def configure_pipeline(monkeypatch, tmp_path):
    dbt = tmp_path / "dbt.exe"
    dbt.write_text("test executable", encoding="utf-8")

    analytics = tmp_path / "run_analytics.py"
    analytics.write_text("# test script", encoding="utf-8")

    history = tmp_path / "reports" / "pipeline_runs.json"
    history_log = tmp_path / "reports" / "pipeline_runs.jsonl"

    monkeypatch.setattr(pipeline, "DBT", dbt)
    monkeypatch.setattr(pipeline, "ANALYTICS_SCRIPT", analytics)
    monkeypatch.setattr(pipeline, "RUN_HISTORY", history)
    monkeypatch.setattr(pipeline, "RUN_HISTORY_LOG", history_log)

    return history, history_log


def test_pipeline_completes_all_stages(monkeypatch, tmp_path):
    history_path, history_log = configure_pipeline(monkeypatch, tmp_path)

    calls = []

    def successful_run(command, cwd, check):
        calls.append(command)
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(pipeline.subprocess, "run", successful_run)

    result = pipeline.main()

    assert result == 0
    assert len(calls) == 2

    history = json.loads(history_path.read_text(encoding="utf-8"))

    assert history["status"] == "success"
    assert len(history["stages"]) == 2
    assert all(stage["status"] == "success" for stage in history["stages"])
    assert all(stage["exit_code"] == 0 for stage in history["stages"])
    assert history["duration_seconds"] >= 0

    records = [
        json.loads(line)
        for line in history_log.read_text(encoding="utf-8").splitlines()
    ]

    assert len(records) == 1
    assert records[0]["run_id"] == history["run_id"]


def test_pipeline_stops_after_failed_dbt_build(monkeypatch, tmp_path):
    history_path, history_log = configure_pipeline(monkeypatch, tmp_path)

    calls = []

    def failing_run(command, cwd, check):
        calls.append(command)
        return SimpleNamespace(returncode=1)

    monkeypatch.setattr(pipeline.subprocess, "run", failing_run)

    result = pipeline.main()

    assert result == 1
    assert len(calls) == 1

    history = json.loads(history_path.read_text(encoding="utf-8"))

    assert history["status"] == "failed"
    assert history["stages"][0]["name"] == "dbt_build"
    assert history["stages"][0]["status"] == "failed"
    assert history["stages"][0]["exit_code"] == 1

    records = [
        json.loads(line)
        for line in history_log.read_text(encoding="utf-8").splitlines()
    ]

    assert len(records) == 1
    assert records[0]["status"] == "failed"


def test_pipeline_detects_missing_dbt(monkeypatch, tmp_path):
    history_path, history_log = configure_pipeline(monkeypatch, tmp_path)

    missing_dbt = tmp_path / "missing-dbt.exe"
    monkeypatch.setattr(pipeline, "DBT", missing_dbt)

    result = pipeline.main()

    assert result == 1

    history = json.loads(history_path.read_text(encoding="utf-8"))

    assert history["status"] == "failed"
    assert "dbt executable not found" in history["error"]
    assert history["stages"] == []

    records = [
        json.loads(line)
        for line in history_log.read_text(encoding="utf-8").splitlines()
    ]

    assert len(records) == 1
    assert records[0]["status"] == "failed"


def test_pipeline_preserves_multiple_run_records(monkeypatch, tmp_path):
    history_path, history_log = configure_pipeline(monkeypatch, tmp_path)

    def successful_run(command, cwd, check):
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(pipeline.subprocess, "run", successful_run)

    first_result = pipeline.main()
    first_history = json.loads(history_path.read_text(encoding="utf-8"))

    second_result = pipeline.main()
    second_history = json.loads(history_path.read_text(encoding="utf-8"))

    records = [
        json.loads(line)
        for line in history_log.read_text(encoding="utf-8").splitlines()
    ]

    assert first_result == 0
    assert second_result == 0
    assert len(records) == 2
    assert records[0]["run_id"] == first_history["run_id"]
    assert records[1]["run_id"] == second_history["run_id"]
    assert records[0]["run_id"] != records[1]["run_id"]
    assert all(record["status"] == "success" for record in records)
    assert second_history["run_id"] == records[-1]["run_id"]


def test_save_history_writes_atomically(monkeypatch, tmp_path):
    history_path = tmp_path / "pipeline_runs.json"

    monkeypatch.setattr(pipeline, "RUN_HISTORY", history_path)

    history = {
        "run_id": "test-run",
        "status": "success",
    }

    pipeline.save_history(history)

    assert json.loads(history_path.read_text(encoding="utf-8")) == history
    assert not history_path.with_name("pipeline_runs.json.tmp").exists()


def test_save_history_preserves_previous_file_on_serialization_failure(
    monkeypatch,
    tmp_path,
):
    history_path = tmp_path / "pipeline_runs.json"
    previous_content = '{"run_id": "previous-run", "status": "success"}'

    history_path.write_text(previous_content, encoding="utf-8")

    monkeypatch.setattr(pipeline, "RUN_HISTORY", history_path)

    with pytest.raises(TypeError, match="not JSON serializable"):
        pipeline.save_history({"run_id": object()})

    assert history_path.read_text(encoding="utf-8") == previous_content
    assert not history_path.with_name("pipeline_runs.json.tmp").exists()
