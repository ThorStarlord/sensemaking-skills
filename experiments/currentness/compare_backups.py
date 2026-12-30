"""Find frozen destination copies containing every supplied archived acknowledgment."""

import argparse
import json
import sqlite3
from pathlib import Path

from reconcile_queue import reconcile


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate archive key")
        result[key] = value
    return result


def compare_backups(queue, destinations, archives):
    records = {}
    for archive in archives:
        data = json.loads(
            Path(archive).read_text(encoding="utf-8"), object_pairs_hook=_unique
        )
        if not isinstance(data, dict) or len(data) != 1:
            raise ValueError("expected one captured action per archive")
        action, record = next(iter(data.items()))
        if action in records:
            raise ValueError("duplicate action across archives")
        if not isinstance(record, dict) or not isinstance(record.get("ack"), dict):
            raise ValueError("missing dispatch acknowledgment")
        records[action] = record
    destinations = list(destinations)
    if not records or not destinations:
        raise ValueError("supply archives and destinations")

    copies = []
    for destination in destinations:
        rows = reconcile(queue, destination, records)["actions"]
        observed = [a for a in sorted(records) if rows[a]["status"] == "observed"]
        copies.append(
            dict(
                destination=str(destination),
                observed=observed,
                exceptions={a: rows[a] for a in sorted(records) if a not in observed},
            )
        )
    return dict(
        action_authorized=False,
        archived_actions=sorted(records),
        approvals_without_archive=sorted(rows.keys() - records.keys()),
        all_archived_actions_observed_in=[
            c["destination"] for c in copies if not c["exceptions"]
        ],
        copies=copies,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queue")
    parser.add_argument("destinations", nargs="+")
    parser.add_argument("--archives", nargs="+", required=True)
    try:
        print(json.dumps(compare_backups(**vars(parser.parse_args())), indent=2))
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.error(str(error))
