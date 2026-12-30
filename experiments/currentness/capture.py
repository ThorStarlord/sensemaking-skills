"""Record one trusted live dispatch result for later offline reconciliation."""

import json
import os

from producer import dispatch
from compare_approval import reader


def dispatch_and_record(queue, destination, action, transition_id, principal, archive):
    """For an already authorized first dispatch only. Reserve a fresh private file."""
    with reader(queue) as db:
        row = db.execute(
            "SELECT request FROM approvals WHERE action=?", (action,)
        ).fetchone()
        if not row or json.loads(row[0])["transition_id"] != transition_id:
            raise ValueError("hold for approval mismatch")
    with os.fdopen(
        os.open(archive, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600),
        "w",
        encoding="utf-8",
    ) as stream:
        result = dispatch(queue, destination, action, principal)
        if result["transition_id"] != transition_id:
            raise ValueError(
                "dispatch executed with unexpected transition, hold for review"
            )
        json.dump(
            {
                action: dict(
                    transition_id=transition_id, principal=principal, ack=result
                )
            },
            stream,
        )
    return result
