def apply(db, event):
    # Keep action stable per actor across retries. Acknowledge after any outer transaction commits.
    actor, action, payload = (event[k] for k in ("actor", "action", "payload"))
    if not all(isinstance(v, str) and v.strip() for v in (actor, action)):
        raise ValueError("missing export identity")
    if not isinstance(payload, str):
        raise ValueError("expected text payload")
    db.execute("SAVEPOINT apply_export")
    try:
        db.execute("""CREATE TABLE IF NOT EXISTS exports (
            actor TEXT NOT NULL, action TEXT NOT NULL, payload TEXT NOT NULL,
            PRIMARY KEY (actor, action))""")
        inserted = db.execute(
            """INSERT INTO exports(actor, action, payload)
            VALUES (?, ?, ?) ON CONFLICT(actor, action) DO NOTHING""",
            (actor, action, payload),
        ).rowcount
        if (
            not inserted
            and db.execute(
                "SELECT payload FROM exports WHERE actor=? AND action=?",
                (actor, action),
            ).fetchone()[0]
            != payload
        ):
            raise ValueError("export identity reused with different payload")
        db.execute("RELEASE apply_export")
    except BaseException:
        db.execute("ROLLBACK TO apply_export")
        db.execute("RELEASE apply_export")
        raise
    return bool(inserted)
