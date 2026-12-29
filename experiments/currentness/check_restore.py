"""Replay an offline backup restore with independent issuer evidence."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from compare_approval import inspect
from producer import Store, build_starter_register, dispatch, issue


def trial(root):
    queue, dest = root / "queue", root / "destination"
    Store(dest).initialize(build_starter_register("probe"))
    initial = dest.read_bytes()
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
    args = queue, dest, "A1", "TR-001", "Ana"
    pending = inspect(*args)
    ack = dispatch(queue, dest, "A1", "Ana")
    assert inspect(*args, ack)["status"] == "observed"
    dest.write_bytes(initial)
    before = queue.read_bytes(), dest.read_bytes()
    assert pending == inspect(*args) == {"status": "unconfirmed"}
    assert (
        inspect(*args, dict(ack, action_id="A2"))["status"] == "acknowledgment conflict"
    )
    held = inspect(*args, ack)
    assert held["status"] == "acknowledged action missing at destination"
    assert held["action_authorized"] is False
    assert before == (queue.read_bytes(), dest.read_bytes())
    print(pending, held)


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        trial(Path(tmp))
