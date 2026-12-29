"""Read-only comparison of an offline approval with a register transition.

Pass the transition ID independently from the original issue record.
A match alone does not establish action identity or authorize dispatch.
"""

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from a.resume import canonical, validate_register


def reader(path):
    return closing(
        sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)
    )


def inspect(queue, destination, action, transition_id, principal=None, ack=None):
    try:
        with reader(queue) as db:
            row = db.execute(
                "SELECT request FROM approvals WHERE action=?", (action,)
            ).fetchone()
        if row is None:
            return {"status": "unknown approval"}
        request = json.loads(row[0])
        request.setdefault("successor_links", [])
        request.setdefault("evidence_and_limits", None)
    except (sqlite3.Error, ValueError, AttributeError, TypeError):
        return {"status": "unknown approval"}

    try:
        with reader(destination) as db:
            db.execute("BEGIN")
            receipt = db.execute(
                "SELECT request, result FROM actions WHERE action_id=?", (action,)
            ).fetchone()
            register = db.execute(
                "SELECT body FROM register WHERE singleton=1"
            ).fetchone()
            if not register:
                return {"status": "unknown destination"}
            transitions = validate_register(json.loads(register[0]))["transitions"]
            saved = next((t for t in transitions if t["id"] == transition_id), None)
            expected = dict(
                action_id=action,
                transition_id=transition_id,
                responsibility_id=request["responsibility_id"],
                prior_state=request["expected_state"],
                resulting_state=request["resulting_state"],
                action_authorized=False,
                semantic_truth_established=False,
            )
            if (
                receipt is None
                and principal is not None
                and request.get("authority") != principal
            ):
                return {
                    "status": "conflict",
                    "changed": ["principal"],
                    "action_authorized": False,
                }
            if ack is not None:
                if (
                    canonical(ack) != canonical(expected)
                    or request["transition_id"] != transition_id
                ):
                    return {
                        "status": "acknowledgment conflict",
                        "action_authorized": False,
                    }
                if receipt is None and saved is None:
                    return {
                        "status": "acknowledged action missing at destination",
                        "next": "Check destination identity and recovery history with issuer",
                        "action_authorized": False,
                    }
            if receipt is None:
                if saved is not None:
                    return {"status": "unbound transition", "action_authorized": False}
                return {"status": "unconfirmed"}
            original, result = map(json.loads, receipt)
            changed = {
                key
                for key in original.keys() | request.keys()
                if key not in original
                or key not in request
                or canonical(original[key]) != canonical(request[key])
            }
            if canonical(result) != canonical(expected):
                changed.add("acknowledgment")
            if principal is not None and principal != original["authority"]:
                changed.add("principal")
            if result["action_id"] != action:
                changed.add("action_id")
            if (
                transition_id != original["transition_id"]
                or transition_id != result["transition_id"]
            ):
                changed.add("transition_id")
            if saved is None:
                changed.add("missing_transition")
            else:
                for field in (
                    "responsibility_id",
                    "expected_state",
                    "resulting_state",
                    "authority",
                    "reason",
                    "evidence",
                    "successor_links",
                ):
                    key = "prior_state" if field == "expected_state" else field
                    if saved[key] != original[field]:
                        changed.add(field)
    except (sqlite3.Error, ValueError, KeyError, AttributeError, TypeError):
        return {"status": "unknown destination"}
    return {
        "status": "conflict" if changed else "observed",
        "transition": transition_id,
        "changed": sorted(changed),
        "principal_checked": principal is not None,
        "action_authorized": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("queue", "destination", "action", "transition_id"):
        parser.add_argument(field)
    parser.add_argument("--principal")

    def parse_ack(value):
        result = json.loads(value)
        if not isinstance(result, dict):
            raise argparse.ArgumentTypeError("expected a dispatch result object")
        return result

    parser.add_argument(
        "--ack", type=parse_ack, help="Independent dispatch result as JSON"
    )
    args = parser.parse_args()
    print(json.dumps(inspect(**vars(args))))
