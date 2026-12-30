"""Compare frozen offline copies against independent issuer records without dispatch."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from compare_approval import inspect, reader


def reconcile(queue, destination, records):
    with reader(queue) as db:
        actions = {row[0] for row in db.execute("SELECT action FROM approvals")}
    rows = {}
    for action in sorted(actions | records.keys()):
        if action not in records:
            result = {"status": "missing issuer record"}
        else:
            record = records[action]
            if not all(
                isinstance(record.get(k), str) and record[k].strip()
                for k in ("transition_id", "principal")
            ):
                raise ValueError("issuer transition_id and principal required")
            result = inspect(
                queue,
                destination,
                action,
                record["transition_id"],
                record["principal"],
                record.get("ack"),
            )
        rows[action] = result
    return {"action_authorized": False, "actions": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queue")
    parser.add_argument("destination")
    parser.add_argument("issuer", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            reconcile(
                args.queue, args.destination, json.loads(args.issuer.read_text())
            ),
            indent=2,
        )
    )
