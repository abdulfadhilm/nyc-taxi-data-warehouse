import json
import shutil
import subprocess
import sys
import sysconfig
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def find_dbt():
    candidates = [
        Path(sysconfig.get_path("scripts")) / "dbt.exe",
        Path(sys.executable).parent / "dbt.exe",
    ]

    for candidate in candidates:
        if candidate.is_file():
            return candidate

    executable = shutil.which("dbt")
    return Path(executable) if executable else None


DBT = find_dbt()
ANALYTICS_SCRIPT = ROOT / "scripts" / "run_analytics.py"
RUN_HISTORY = ROOT / "reports" / "pipeline_runs.json"
RUN_HISTORY_LOG = ROOT / "reports" / "pipeline_runs.jsonl"


def utc_now():
    return datetime.now(UTC).isoformat()


def save_history(history):
    RUN_HISTORY.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = RUN_HISTORY.with_name(f"{RUN_HISTORY.name}.tmp")

    try:
        temporary_path.write_text(
            json.dumps(history, indent=2),
            encoding="utf-8",
        )
        temporary_path.replace(RUN_HISTORY)
    finally:
        temporary_path.unlink(missing_ok=True)


def append_history(history):
    RUN_HISTORY_LOG.parent.mkdir(parents=True, exist_ok=True)

    with RUN_HISTORY_LOG.open("a", encoding="utf-8") as file:
        file.write(json.dumps(history) + "\n")


def run_stage(name, command, history):
    stage = {
        "name": name,
        "started_at": utc_now(),
        "status": "running",
    }

    history["stages"].append(stage)
    save_history(history)

    start = time.perf_counter()

    print(f"\n===== {name} =====", flush=True)

    try:
        result = subprocess.run(
            command,
            cwd=ROOT,
            check=False,
        )

        stage["duration_seconds"] = round(
            time.perf_counter() - start,
            3,
        )

        stage["finished_at"] = utc_now()
        stage["exit_code"] = result.returncode
        stage["status"] = "success" if result.returncode == 0 else "failed"

        save_history(history)

        if result.returncode != 0:
            raise RuntimeError(f"{name} failed with exit code {result.returncode}")

        print(
            f"{name} completed in {stage['duration_seconds']} seconds.",
            flush=True,
        )

    except Exception as error:
        stage["duration_seconds"] = round(
            time.perf_counter() - start,
            3,
        )
        stage["finished_at"] = utc_now()
        stage["status"] = "failed"
        stage["error"] = str(error)

        save_history(history)
        raise


def main():
    history = {
        "run_id": str(uuid.uuid4()),
        "started_at": utc_now(),
        "status": "running",
        "project": "nyc-taxi-data-warehouse",
        "stages": [],
    }

    start = time.perf_counter()

    try:
        if DBT is None or not DBT.is_file():
            raise FileNotFoundError(f"dbt executable not found: {DBT}")

        if not ANALYTICS_SCRIPT.is_file():
            raise FileNotFoundError(f"Analytics script not found: {ANALYTICS_SCRIPT}")

        run_stage(
            "dbt_build",
            [str(DBT), "build"],
            history,
        )

        run_stage(
            "analytics_export",
            [sys.executable, str(ANALYTICS_SCRIPT)],
            history,
        )

        history["status"] = "success"

    except Exception as error:
        history["status"] = "failed"
        history["error"] = str(error)

        print(
            f"\nPIPELINE FAILED: {error}",
            file=sys.stderr,
        )

    finally:
        history["finished_at"] = utc_now()
        history["duration_seconds"] = round(
            time.perf_counter() - start,
            3,
        )

        save_history(history)
        append_history(history)

        print("\n===== PIPELINE EXECUTION SUMMARY =====")
        print(json.dumps(history, indent=2))

    return 0 if history["status"] == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
