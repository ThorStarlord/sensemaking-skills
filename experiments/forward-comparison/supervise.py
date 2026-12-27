"""Offline review of SDK v1 delegated work. Never resume or infer delivery."""

import argparse
import json
from pathlib import Path


def ident(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected nonempty identifier")
    return value


def review(windows):
    histories, gaps, rows, root_alerts = {}, [], [], []
    last_window, completed = {}, {}
    for number, data in enumerate(windows):
        if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
            raise ValueError("expected v1")
        root = ident(data.get("session_id"))
        kind, receipt = data.get("receipt_kind"), data.get("receipt_id")
        notes = data.get("notifications", [])
        if not isinstance(notes, list):
            raise ValueError("invalid notifications")
        if data.get("status") not in ("completed", "interrupted", "in_progress"):
            raise ValueError("invalid status")
        alerts = []
        if data.get("interruption") is not None:
            alerts.append("interruption recorded")
        if any(r["action"] == "detached" for r in data.get("recoveries", [])):
            alerts.append("dependency detached")
        if data.get("finish_reason") == "max-tokens":
            alerts.append("root at token limit")
        if alerts:
            root_alerts.append(dict(root=root, input=number, issues=alerts))
        if kind is None and receipt is None:
            key = root, None, number
        elif kind in ("prompt", "command"):
            key = root, kind, ident(receipt)
        else:
            raise ValueError("invalid receipt")
        history = histories.setdefault(key, [])
        if len(notes) < len(history):
            raise ValueError("receipt history regressed")
        last_window[key] = number, data["status"]
        if data["status"] == "completed":
            outcome = (data.get("final_response", ""), data.get("finish_reason"))
            if completed.setdefault(key, outcome) != outcome:
                raise ValueError("conflicting completed outcomes")
        for index, note in enumerate(notes):
            encoded = json.dumps(note, sort_keys=True, allow_nan=False)
            if index < len(history):
                if history[index][0] != encoded:
                    raise ValueError(
                        f"conflicting notification at input {number}, index {index}"
                    )
            else:
                history.append((encoded, note, [number, index]))
    for key, (number, status) in last_window.items():
        if status != "completed":
            gaps.append({"input": number, "issue": "incomplete root window"})
        if not histories[key]:
            gaps.append({"input": number, "issue": "empty window"})
    for (root, kind, receipt), history in histories.items():
        edges = {}
        for _, note, at in history:
            method, payload = ident(note.get("method")), note["payload"]
            if not isinstance(payload, dict):
                raise ValueError("invalid payload")
            if method == "session.event":
                event = payload["event"]
                if event.get("type") == "turn/end" and payload.get("sessionId") != root:
                    if (event.get("data") or {}).get("reason", {}).get(
                        "kind"
                    ) != "completed":
                        gaps.append(
                            dict(
                                at=at,
                                child=ident(payload.get("sessionId")),
                                issue="inspect child turn",
                            )
                        )
                continue
            if method not in ("subagent.started", "subagent.finished"):
                continue
            edge = (
                ident(payload.get("parentSessionId")),
                ident(payload.get("childSessionId")),
            )
            if edge[0] == edge[1]:
                raise ValueError("self delegation")
            row = edges.setdefault(
                edge,
                dict(
                    root=root,
                    parent=edge[0],
                    child=edge[1],
                    receipt_kind=kind,
                    receipt_id=receipt if kind else None,
                    starts=[],
                    finishes=[],
                    issues=[],
                ),
            )
            if method == "subagent.started":
                row["starts"].append(at)
            else:
                row["finishes"].append(at)
                if not row["starts"]:
                    row["issues"].append("no start observed when finish arrived")
                if (
                    payload.get("status") != "ok"
                    or payload.get("stopReason") != "completed"
                ):
                    row["issues"].append(
                        "max-tokens"
                        if payload.get("stopReason") == "max-tokens"
                        else "verify outcome"
                    )
        for row in edges.values():
            if kind is None:
                row["issues"].append("no receipt identity")
            if len(row["starts"]) != 1 or len(row["finishes"]) != 1:
                row["issues"].append("missing or ambiguous boundary")
            rows.append(row)
    groups = {}
    for row in rows:
        groups.setdefault((row["root"], row["parent"], row["child"]), []).append(row)
    return dict(
        root_alerts=root_alerts,
        coverage_gaps=gaps,
        coordinates="Zero-based [input, notification]",
        review=[
            [r for r in group if r["issues"]]
            for group in groups.values()
            if any(r["issues"] for r in group)
        ],
        unflagged=[r for r in rows if not r["issues"]],
        limit="Groups share root, parent and child IDs only. Verify assignment and delivery before acting.",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        result = review(
            json.loads(path.read_text(encoding="utf8")) for path in args.files
        )
    except (KeyError, AttributeError, TypeError, ValueError, OSError):
        parser.error("invalid or conflicting checkpoint evidence")
    print(json.dumps(result, indent=2))
    return int(
        bool(result["root_alerts"] or result["review"] or result["coverage_gaps"])
    )


if __name__ == "__main__":
    raise SystemExit(main())
