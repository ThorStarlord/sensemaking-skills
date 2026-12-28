"""Tiny, idempotent SQLite-backed local exporter.

The receipt is the idempotency key.  It is deliberately independent of the
payload: two intentional actions are allowed to export the same payload.
"""

import sqlite3


def apply(db: sqlite3.Connection, event: dict) -> str:
    """Export *event* once and return its receipt.

    Replaying an event after a lost acknowledgement is safe: the existing
    export is checked and its receipt is returned again.  Reusing a receipt
    for different event contents is rejected rather than silently merging
    unrelated actions.
    """
    if not isinstance(db, sqlite3.Connection):
        raise TypeError("db must be a sqlite3.Connection")
    if not isinstance(event, dict):
        raise TypeError("event must be a dict")

    values = {}
    for name in ("actor", "action", "receipt", "payload"):
        value = event.get(name)
        if not isinstance(value, str):
            raise TypeError(f"event[{name!r}] must be a string")
        values[name] = value
    for name in ("actor", "action", "receipt"):
        if not values[name]:
            raise ValueError(f"event[{name!r}] must not be empty")

    # A savepoint preserves a caller's surrounding transaction while keeping
    # table creation and insertion atomic for this operation.
    savepoint = "exporter_apply"
    db.execute(f"SAVEPOINT {savepoint}")
    try:
        db.execute(
            "CREATE TABLE IF NOT EXISTS exports ("
            "receipt TEXT PRIMARY KEY, actor TEXT NOT NULL, action TEXT NOT NULL, "
            "payload TEXT NOT NULL)"
        )
        db.execute(
            "INSERT OR IGNORE INTO exports (receipt, actor, action, payload) "
            "VALUES (?, ?, ?, ?)",
            (values["receipt"], values["actor"], values["action"], values["payload"]),
        )
        row = db.execute(
            "SELECT actor, action, payload FROM exports WHERE receipt = ?",
            (values["receipt"],),
        ).fetchone()
        if row is None:  # Defensive: should be impossible after INSERT OR IGNORE.
            raise RuntimeError("export receipt was not recorded")
        if tuple(row) != (values["actor"], values["action"], values["payload"]):
            raise ValueError("receipt is already used for a different event")
        db.execute(f"RELEASE SAVEPOINT {savepoint}")
    except Exception:
        db.execute(f"ROLLBACK TO SAVEPOINT {savepoint}")
        db.execute(f"RELEASE SAVEPOINT {savepoint}")
        raise
    return values["receipt"]


# Handoff: `exports.receipt` is the idempotency key; `payload` is never used
# for deduplication, so repeated intentional payloads remain inspectable.
