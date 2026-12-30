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
        request = json.loads(row[0]) if row else {}
        if (
            not all(
                isinstance(value, str) and value.strip()
                for value in (action, transition_id, principal)
            )
            or request.get("transition_id") != transition_id
            or request.get("authority") != principal
        ):
            raise ValueError("hold for approval mismatch")
    with os.fdopen(
        os.open(archive, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600),
        "w",
        encoding="utf-8",
    ) as stream:
        result = dispatch(
            queue, destination, action, principal, expected_request=row[0]
        )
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
