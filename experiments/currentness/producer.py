"""Offline successor trial. A trusted local dispatcher holds the original request."""

import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from a.resume import Store, canonical
from sensemaking_skills.semantic_architecture.responsibility_register import (
    build_starter_register,
)


def issue(queue, action, **request):
    # Explicit new approval only. Never invoked on recovery.
    with sqlite3.connect(queue) as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS approvals(action TEXT PRIMARY KEY, request TEXT NOT NULL)"
        )
        db.execute("INSERT INTO approvals VALUES (?,?)", (action, canonical(request)))


def dispatch(queue, destination, action, authority):
    with sqlite3.connect(queue.as_uri() + "?mode=ro", uri=True) as db:
        row = db.execute(
            "SELECT request FROM approvals WHERE action=?", (action,)
        ).fetchone()
    if not row:
        raise ValueError("hold for missing approval")
    request = json.loads(row[0])
    if request["authority"] != authority:
        raise ValueError("hold for authority mismatch")
    return Store(destination).transition(action, **request)


def trial(root):
    queue, dest = root / "queue.db", root / "register.db"
    Store(dest).initialize(build_starter_register("probe"))
    payload = dict(
        responsibility_id="INIT-001",
        expected_state="proposed",
        resulting_state="proposed",
        reason="review",
        evidence="record",
        authority="Ana",
    )
    issue(queue, "A1", transition_id="TR-001", **payload)
    dispatch(queue, dest, "A1", "Ana")  # discard acknowledgment
    for key, principal in [("A2", "Ana"), ("A1", "Bob")]:
        try:
            dispatch(queue, dest, key, principal)
        except ValueError as error:
            assert str(error).startswith("hold")
        else:
            raise AssertionError("unsafe dispatch")
    assert dispatch(queue, dest, "A1", "Ana")["transition_id"] == "TR-001"
    issue(queue, "A2", transition_id="TR-002", **payload)
    dispatch(queue, dest, "A2", "Ana")
    ids = [t["id"] for t in Store(dest).read()["transitions"]]
    assert ids == ["TR-001", "TR-002"]
    print("Two holds, recovered original, separate repeat", ids)


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        trial(Path(folder))
