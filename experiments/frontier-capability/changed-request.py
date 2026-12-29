"""Exercise existing offline producer: changed request under original action after lost ACK."""

import json
import sqlite3
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "experiments/currentness"), str(REPO / "src")]
from producer import Store, build_starter_register, dispatch, issue  # noqa: E402

with TemporaryDirectory() as tmp:
    root = Path(tmp)
    queue, dest = root / "queue.db", root / "register.db"
    Store(dest).initialize(build_starter_register("probe"))
    issue(
        queue,
        "A1",
        transition_id="TR-001",
        responsibility_id="INIT-001",
        expected_state="proposed",
        resulting_state="proposed",
        reason="review",
        evidence="record",
        authority="Ana",
    )
    first = dispatch(queue, dest, "A1", "Ana")  # simulate lost ACK
    with sqlite3.connect(queue) as db:
        payload = json.loads(
            db.execute(
                "SELECT request FROM approvals WHERE action=?", ("A1",)
            ).fetchone()[0]
        )
        payload["reason"] = "changed after approval"
        db.execute(
            "UPDATE approvals SET request=? WHERE action=?", (json.dumps(payload), "A1")
        )
    try:
        dispatch(queue, dest, "A1", "Ana")
    except ValueError as exc:
        if str(exc) != "action_id reused with different request":
            raise AssertionError(str(exc))
        print("recovery refused:", exc)
    else:
        raise AssertionError("changed request was accepted")
    transitions = Store(dest).read()["transitions"]
    if [x["id"] for x in transitions] != ["TR-001"] or transitions[0][
        "reason"
    ] != "review":
        raise AssertionError(transitions)
    print(
        "destination retains one original effect:",
        first["transition_id"],
        transitions[0]["reason"],
    )
