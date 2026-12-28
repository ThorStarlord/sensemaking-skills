"""Inspect receipt continuity in two SDK checkpoint JSON files; never execute actions."""

import argparse
import json
import sys


def compare(a, b):
    for item in (a, b):
        if not isinstance(item, dict) or item.get("schema_version") != 1:
            raise ValueError("expected SDK checkpoint schema_version 1")
        if not isinstance(item.get("session_id"), str) or not item["session_id"]:
            raise ValueError("missing session_id")
        if item.get("receipt_kind") not in ("prompt", "command", None):
            raise ValueError("invalid receipt_kind")
        if item.get("receipt_id") is not None and not isinstance(
            item["receipt_id"], str
        ):
            raise ValueError("invalid receipt_id")
    complete = all(x.get("receipt_kind") and x.get("receipt_id") for x in (a, b))
    if not complete:
        relation = "unknown: receipt identity missing"
    elif a["session_id"] != b["session_id"]:
        relation = "different sessions"
    elif (a["receipt_kind"], a["receipt_id"]) == (b["receipt_kind"], b["receipt_id"]):
        relation = "same session and receipt"
    else:
        relation = "same session, different receipts"
    return {
        "receipt_relation": relation,
        "decision": "hold",
        "reason": "Receipt relation does not establish action identity, authority, or destination effect. Verify those independently before retrying.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first")
    parser.add_argument("second")
    args = parser.parse_args()
    try:
        with open(args.first, encoding="utf-8") as f:
            a = json.load(f)
        with open(args.second, encoding="utf-8") as f:
            b = json.load(f)
        print(json.dumps(compare(a, b), indent=2))
    except (OSError, ValueError) as e:
        print("Cannot inspect checkpoint: " + str(e), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
