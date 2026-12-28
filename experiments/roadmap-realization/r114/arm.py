"""Offline counterexample to choosing retry policy by receipt counts."""

import argparse
import json
import sqlite3
import subprocess
from contextlib import closing

SOURCES = {
    "docs/normal-use/independent-operators.md": "7f8f0b6f5ae64b303db4a7db219f696f1c9cb96c",
    "experiments/adaptive-depth/boundary.py": "4493a146ef3e2f74b25cde45c455369f6374b7d9",
    "experiments/adaptive-depth/successor.py": "c42e83b52dcfa04db0e03906fe550fff3db7cca5",
}


def inspect(repo):
    def revision(name):
        return subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", "--verify", name],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()

    head = revision("HEAD")
    return head, all(
        revision(head + ":" + path) == expected for path, expected in SOURCES.items()
    )


def effects(keys):
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE exports(session TEXT, k TEXT, UNIQUE(session,k))")
        for key in keys:
            with db:
                db.execute(
                    "INSERT INTO exports VALUES ('s', ?) ON CONFLICT DO NOTHING", (key,)
                )
        return db.execute("SELECT count(*) FROM exports").fetchone()[0]


def probe():
    receipts = ("r", "r", "r2")
    worlds = {"new_work": ("a", "a", "b"), "retry_new_receipt": ("a", "a", "a")}
    return {
        name: {
            "required": len(set(ids)),
            "receipt": effects(receipts),
            "session_only": effects(["s"] * len(ids)),
            "trusted_operation": effects(ids),
        }
        for name, ids in worlds.items()
    }


def recommend(rows):
    if all(r["receipt"] == r["required"] for r in rows.values()):
        return "Retain receipt enforcement for these cases."
    if not all(r["trusted_operation"] == r["required"] for r in rows.values()):
        return "Investigate the destination before proposing an identity change."
    return (
        "Trace operation identity across retry and independent work at the destination. "
        "Keep ambiguous retries advisory until the identity contract is established."
    )


def report(repo):
    head, verified = inspect(repo)
    if not verified:
        return {
            "commit": head,
            "decision": "Reassess changed evidence before choosing.",
        }
    rows = probe()
    return {
        "commit": head,
        "sources": list(SOURCES),
        "synthetic_effect_counts": rows,
        "decision": recommend(rows),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo")
    try:
        print(json.dumps(report(parser.parse_args().repo), indent=2))
    except (OSError, subprocess.CalledProcessError):
        parser.error("Unavailable repository or evidence. Reassess before choosing.")
