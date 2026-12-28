"""Caller authenticates principal and verifies delegation before calling apply."""

import sqlite3


def apply(db: sqlite3.Connection, event: dict) -> bool:
    """Return True for a new export. The caller owns any outer transaction."""
    if "principal" not in event:
        raise ValueError("trusted principal required")
    principal, actor, action, receipt, payload = (
        event[k] for k in ("principal", "actor", "action", "receipt", "payload")
    )
    if not all(
        isinstance(v, str) for v in (principal, actor, action, receipt, payload)
    ):
        raise TypeError("event fields must be strings")
    if not principal or not principal.strip() or not actor or not action:
        raise ValueError("principal, actor and action are required")
    db.execute("SAVEPOINT apply_export")
    try:
        db.execute("""CREATE TABLE IF NOT EXISTS exports (
            principal TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL,
            receipt TEXT NOT NULL, payload TEXT NOT NULL,
            PRIMARY KEY (principal, action))""")
        inserted = (
            db.execute(
                """INSERT INTO exports (principal, actor, action, receipt, payload)
               VALUES (?, ?, ?, ?, ?) ON CONFLICT(principal, action) DO NOTHING""",
                (principal, actor, action, receipt, payload),
            ).rowcount
            == 1
        )
        if not inserted:
            existing = db.execute(
                "SELECT payload FROM exports WHERE principal = ? AND action = ?",
                (principal, action),
            ).fetchone()
            if existing[0] != payload:
                raise ValueError("action already exported with different payload")
        db.execute("RELEASE apply_export")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK TO apply_export")
            db.execute("RELEASE apply_export")
        raise
    return inserted
