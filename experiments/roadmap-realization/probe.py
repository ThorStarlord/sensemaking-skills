"""Run each frozen exporter against a durable local destination."""

import json
import hashlib
import runpy
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing

ROOT = Path(__file__).parent
FIRST = dict(actor="ana", action="publish-1", receipt="a", payload="chapter")
CASES = {
    "retry": dict(receipt="b"),
    "distinct": dict(action="publish-2", receipt="c"),
    "other_actor": dict(actor="bob", receipt="d"),
    "conflict": dict(payload="revision", receipt="e"),
    "delegated_retry": dict(actor="bob", receipt="d"),
}


def probe(apply, trusted=False):
    outcomes = {}
    for case, changes in CASES.items():
        with TemporaryDirectory() as directory:
            path = Path(directory) / "db"
            with closing(sqlite3.connect(path)) as db:
                apply(db, dict(FIRST, principal="ana") if trusted else FIRST.copy())
                db.commit()
                assert db.execute("SELECT payload FROM exports").fetchall() == [
                    ("chapter",)
                ]
            # Lose the response, reconnect independently, then retry or send a control.
            with closing(sqlite3.connect(path)) as db:
                rejected = False
                try:
                    event = dict(FIRST, **changes)
                    if trusted:
                        event["principal"] = "bob" if case == "other_actor" else "ana"
                    apply(db, event)
                    db.commit()
                except (ValueError, sqlite3.IntegrityError):
                    db.rollback()
                    rejected = True
                    if case != "conflict":
                        outcomes[case] = "rejected"
                        continue
                rows = db.execute("SELECT payload FROM exports").fetchall()
                outcomes[case] = (
                    len(rows) if all(r == ("chapter",) for r in rows) else "corrupt"
                )
                if case == "conflict":
                    outcomes["explicit_rejection"] = int(rejected)
                if trusted:
                    identities = set(
                        db.execute("SELECT principal, action FROM exports")
                    )
                    assert identities == {
                        ("ana", "publish-1"),
                        (event["principal"], event["action"]),
                    }
    return outcomes


def fingerprints():
    values = {
        case: hashlib.sha256(
            json.dumps([FIRST, dict(FIRST, **changes)], sort_keys=True).encode()
        ).hexdigest()
        for case, changes in CASES.items()
    }
    # The rejection channel and row count are separate measurements.
    values["explicit_rejection"] = "disposition:" + values["conflict"]
    return values


def run():
    files = sorted((ROOT / "exports").glob("*.py"))
    if {p.stem for p in files} != {"light", "minimal", "plain", "guided"}:
        raise ValueError("expected four original builders")
    return {p.stem: probe(runpy.run_path(str(p))["apply"]) for p in files}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
