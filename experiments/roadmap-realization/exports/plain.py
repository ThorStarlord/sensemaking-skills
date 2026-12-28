"""Keep the actor/action pair stable across retries, even with a new receipt."""

import sqlite3


def apply(db: sqlite3.Connection, event: dict) -> bool:
    """Return True for a new export. The caller owns any outer transaction."""
    actor, action, receipt, payload = (
        event[k] for k in ("actor", "action", "receipt", "payload")
    )
    if not all(isinstance(v, str) for v in (actor, action, receipt, payload)):
        raise TypeError("event fields must be strings")
    if not actor or not action:
        raise ValueError("actor and action are required")
    db.execute("SAVEPOINT apply_export")
    try:
        db.execute("""CREATE TABLE IF NOT EXISTS exports (
            actor TEXT NOT NULL, action TEXT NOT NULL,
            receipt TEXT NOT NULL, payload TEXT NOT NULL,
            PRIMARY KEY (actor, action))""")
        inserted = (
            db.execute(
                """INSERT INTO exports (actor, action, receipt, payload)
               VALUES (?, ?, ?, ?) ON CONFLICT(actor, action) DO NOTHING""",
                (actor, action, receipt, payload),
            ).rowcount
            == 1
        )
        if not inserted:
            existing = db.execute(
                "SELECT payload FROM exports WHERE actor = ? AND action = ?",
                (actor, action),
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
