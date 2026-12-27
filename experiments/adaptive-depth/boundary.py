"""Exploratory follow-up. The SQLite insertion itself is the modeled effect."""
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from decision import decide, review
from deepseek_harness import SessionCheckpoint, save_checkpoint


def simulate(root, protected):
    path, ledger = root / "job.json", root / "ledger.json"
    save_checkpoint(SessionCheckpoint(
        "s", "interrupted", receipt_kind="prompt", receipt_id="r",
        events=[{"type": "assistant/message"}],
    ), path)
    ledger.write_text(json.dumps([dict(session="s", receipt="r", state="pending")]))
    tokens = [review([path], ledger) for _ in range(2)]
    decisions = [decide(t, [path], ledger) for t in tokens]
    if decisions != ["continue", "continue"]:
        raise RuntimeError("could not establish overlapping approvals")
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE exports(session TEXT NOT NULL, receipt TEXT NOT NULL)")
        if protected:
            db.execute("CREATE UNIQUE INDEX once_per_job ON exports(session,receipt)")
        # Both workers have read the pending projection before either acts.
        # A different receipt must remain eligible.
        for receipt in ("r", "r", "r2"):
            with db:
                db.execute("INSERT INTO exports VALUES ('s', ?) ON CONFLICT DO NOTHING", (receipt,))
        return db.execute("SELECT receipt,count(*) FROM exports GROUP BY receipt ORDER BY receipt").fetchall()
    finally:
        db.close()


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        for protected in (False, True):
            counts = simulate(Path(folder), protected)
            print("unique", protected, counts)
            if counts != [("r", 1 if protected else 2), ("r2", 1)]:
                raise RuntimeError("unexpected number of local effects")
