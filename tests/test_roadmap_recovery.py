"""Reproduce successor discoveries without importing the experimental CLI globally."""

import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]


def run_case(folder, *command):
    return subprocess.check_output(
        [sys.executable, *command],
        cwd=ROOT / "experiments" / folder,
        env=dict(os.environ, PYTHONPATH=str(ROOT / "src")),
        text=True,
    )


def test_interrupted_closure_in_new_process():
    assert "TR-AUTO-0001 external_blocker" in run_case(
        "frontier-capability", "process_return.py"
    )


def test_offline_and_restore():
    run_case("currentness", "check_comparison.py")
    assert "acknowledged action missing" in run_case("currentness", "check_restore.py")


@pytest.mark.parametrize(
    "key",
    ["reason", "authority", "expected_state", "action_authorized", "resulting_state"],
)
def test_incomplete_or_changed_evidence(tmp_path, key):
    run_case(
        "currentness",
        "-c",
        "from producer import trial, Path; import sys; trial(Path(sys.argv[1]))",
        str(tmp_path),
    )
    queue, dest = tmp_path / "queue.db", tmp_path / "register.db"
    table, column, field = (
        ("actions", "result", "action_id")
        if key in ("action_authorized", "resulting_state")
        else ("approvals", "request", "action")
    )
    db = sqlite3.connect(
        dest if key in ("action_authorized", "resulting_state") else queue
    )
    try:
        with db:
            data = json.loads(
                db.execute(
                    f"SELECT {column} FROM {table} WHERE {field}='A1'"
                ).fetchone()[0]
            )
            if key in ("action_authorized", "resulting_state"):
                data[key] = True if key == "action_authorized" else "active"
            elif key == "expected_state":
                data[key] = "active"
            else:
                del data[key]
            db.execute(
                f"UPDATE {table} SET {column}=? WHERE {field}='A1'", (json.dumps(data),)
            )
    finally:
        db.close()
    answer = json.loads(
        run_case(
            "currentness", "compare_approval.py", str(queue), str(dest), "A1", "TR-001"
        )
    )
    assert answer["status"] == "conflict"
    assert answer["action_authorized"] is False
