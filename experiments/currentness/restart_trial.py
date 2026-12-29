"""Run with python experiments/currentness/restart_trial.py."""

import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from producer import Store, build_starter_register, dispatch, issue


def restart(root, crash=False):
    queue = root / "queue.db"
    with sqlite3.connect(queue) as db:
        db.execute("CREATE TABLE IF NOT EXISTS received(action TEXT PRIMARY KEY)")
        pending = db.execute(
            "SELECT action, request FROM approvals WHERE action NOT IN "
            "(SELECT action FROM received) ORDER BY rowid"
        ).fetchall()
    for action, body in pending:
        receipt = dispatch(
            queue, root / "register.db", action, json.loads(body)["authority"]
        )
        if crash:
            os._exit(41)
        if receipt["action_id"] != action:
            raise RuntimeError("wrong receipt")
        with sqlite3.connect(queue) as db:
            db.execute("INSERT INTO received VALUES (?)", (action,))
        print(action)


def trial(root):
    dest = root / "register.db"
    Store(dest).initialize(build_starter_register("probe"))

    def approve(n):
        issue(
            root / "queue.db",
            f"A{n}",
            transition_id=f"TR-{n:03}",
            responsibility_id="INIT-001",
            expected_state="proposed",
            resulting_state="proposed",
            reason="review",
            evidence="record",
            authority="Ana",
        )

    def session(mode, code, output, ids):
        run = subprocess.run(
            [sys.executable, __file__, str(root), mode], capture_output=True, text=True
        )
        actual = [t["id"] for t in Store(dest).read()["transitions"]]
        if (run.returncode, run.stdout.split(), actual) != (code, output, ids):
            raise AssertionError((run, actual))
        print(mode, run.returncode, run.stdout.split(), actual)

    approve(1)
    session("crash", 41, [], ["TR-001"])
    approve(2)  # genuine identical approval while first acknowledgment missing
    both = ["TR-001", "TR-002"]
    session("resume", 0, ["A1", "A2"], both)
    session("resume", 0, [], both)
    approve(3)  # erroneous reissue of A1 in the control
    session("resume", 0, ["A3"], both + ["TR-003"])


if __name__ == "__main__":
    if len(sys.argv) == 1:
        with TemporaryDirectory() as folder:
            trial(Path(folder).resolve())
    elif len(sys.argv) == 3 and sys.argv[2] in {"resume", "crash"}:
        restart(Path(sys.argv[1]), sys.argv[2] == "crash")
    else:
        sys.exit("expected no arguments or a trial directory and crash|resume")
