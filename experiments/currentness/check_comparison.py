"""Exercise existing offline producer: changed request under original action after lost ACK."""

import json
import sqlite3
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from producer import Store, build_starter_register, dispatch, issue

from compare_approval import inspect


def trial(tmp):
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
    print(inspect(queue, dest, "A1", "TR-001"))
    assert inspect(queue, dest, "A1", "TR-001")["status"] == "observed"
    assert inspect(queue, dest, "A1", "TR-002")["status"] == "conflict"
    assert inspect(queue, dest, "A1", "TR-001", "Bob")["changed"] == ["principal"]
    assert inspect(queue, dest, "A1", "TR-001", "Ana")["status"] == "observed"
    blank = root / "empty"
    blank.touch()
    assert inspect(queue, blank, "A1", "TR-001")["status"] == "unknown destination"
    assert blank.read_bytes() == b""
    assert (
        inspect(queue, root / "missing", "A1", "TR-001")["status"]
        == "unknown destination"
    )
    assert not (root / "missing").exists()
    with sqlite3.connect(queue) as db:
        payload = json.loads(
            db.execute(
                "SELECT request FROM approvals WHERE action=?", ("A1",)
            ).fetchone()[0]
        )
        issue(queue, "A2", **payload)
        before = queue.read_bytes(), dest.read_bytes()
        assert inspect(queue, dest, "A2", "TR-001")["status"] == "unbound transition"
        assert before == (queue.read_bytes(), dest.read_bytes())
        print("A2 has no matching action receipt. Both files unchanged.")
        payload["reason"] = "changed after approval"
        db.execute(
            "UPDATE approvals SET request=? WHERE action=?", (json.dumps(payload), "A1")
        )
    print(inspect(queue, dest, "A1", "TR-001"))
    assert "reason" in inspect(queue, dest, "A1", "TR-001")["changed"]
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


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        trial(tmp)
