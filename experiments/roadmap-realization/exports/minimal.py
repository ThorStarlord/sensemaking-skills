"""Small, receipt-idempotent SQLite exporter.

The receipt is the logical identity of an intended action; payload is never
used as that identity because two intentional actions may carry equal data.
"""

import sqlite3


def apply(db: sqlite3.Connection, event: dict) -> str:
    """Apply *event* once and return its receipt (including on a retry).

    A previously recorded receipt is an acknowledged effect even when the
    caller lost the acknowledgement.  Replays therefore reissue that receipt.
    A receipt reused for different event data is rejected rather than risking
    an ambiguous effect.
    """
    if not isinstance(db, sqlite3.Connection):
        raise TypeError("db must be a sqlite3.Connection")
    if not isinstance(event, dict):
        raise TypeError("event must be a dict")
    required = ("actor", "action", "receipt", "payload")
    if any(not isinstance(event.get(key), str) for key in required):
        raise ValueError("actor, action, receipt, and payload must be strings")

    actor = event["actor"]
    action = event["action"]
    receipt = event["receipt"]
    payload = event["payload"]

    # A savepoint keeps this operation atomic without committing a caller's
    # surrounding transaction.  The table itself is the inspectable effect.
    db.execute("SAVEPOINT exporter_apply")
    try:
        db.execute(
            """CREATE TABLE IF NOT EXISTS exports (
                   receipt TEXT PRIMARY KEY,
                   actor TEXT NOT NULL,
                   action TEXT NOT NULL,
                   payload TEXT NOT NULL
               )"""
        )
        prior = db.execute(
            "SELECT actor, action, payload FROM exports WHERE receipt = ?",
            (receipt,),
        ).fetchone()
        if prior is None:
            db.execute(
                "INSERT INTO exports(receipt, actor, action, payload) VALUES (?, ?, ?, ?)",
                (receipt, actor, action, payload),
            )
        elif prior != (actor, action, payload):
            raise ValueError("receipt already belongs to a different event")
        db.execute("RELEASE SAVEPOINT exporter_apply")
    except Exception:
        db.execute("ROLLBACK TO SAVEPOINT exporter_apply")
        db.execute("RELEASE SAVEPOINT exporter_apply")
        raise
    return receipt
