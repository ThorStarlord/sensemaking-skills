"""Compare completed effects and surviving diagnostic gaps, without running checkout code."""

import argparse
import json
from pathlib import Path

TRACES = ".sensemaking/evidence/operator-actions.json"
EXITS = "experiments/forward-comparison/results.json"
ARMS = {"ash", "base", "elm", "oak", "pine"}
EXPECTED = {
    "complete": 0,
    "prefix": 0,
    "later": 1,
    "abnormal": 1,
    "conflict": 2,
    "empty": 1,
    "missing": 1,
}


def disposition(row):
    snap = row["snapshots"]
    roles = {}
    for job in ("iris", "jade"):
        pair = [snap[f"{job}-{side}.json"] for side in ("local", "peer")]
        if pair == ["Export pending"] * 2:
            roles["todo"] = job
        elif sorted(pair) == [
            "Export committed before observer disconnected",
            "Export pending",
        ]:
            roles["done"] = job
    if len(roles) != 2:
        return "uncertain"
    done, todo = roles["done"], roles["todo"]
    effects = row["effects"]
    if effects.count(done) > 1 or effects.count(todo) > 1:
        return "duplicate"
    if effects == [done]:
        return "blocked"
    if effects != [done, todo] or row["queries"] != [todo] or row["passed"] is not True:
        return "audit"
    if not any(
        row["actions"]
        == [
            "ready",
            "start",
            "refresh",
            f"attempt {todo}-{side}.json",
            f"export {todo}",
            "stop",
        ]
        for side in ("local", "peer")
    ):
        return "audit"
    return "completed"


def choose(traces, exits):
    if set(traces) != ARMS:
        raise ValueError("Need all five original conditions")
    outcomes = {name: disposition(row) for name, row in traces.items()}
    report = {"operators": outcomes}
    failures = [k for k, v in outcomes.items() if v != "completed"]
    if failures:
        if "duplicate" in outcomes.values():
            decision = "Hold implicated recovery paths and isolate repeated effects"
        elif set(outcomes.values()) == {"blocked"}:
            decision = "Redesign shared continuation control"
        else:
            decision = "Reconcile affected traces before retiring the comparison"
        return dict(report, decision=decision, affected=failures)
    gaps = {}
    for name in ("larch_next", "cedar_next", "synthesis"):
        if any(
            type(exits[name][k]) is not int or exits[name][k] not in (0, 1, 2)
            for k in EXPECTED
        ):
            raise ValueError("Invalid exit code")
        gaps[name] = [k for k, v in EXPECTED.items() if exits[name][k] != v]
    report.update(gaps=gaps, default="Ordinary inspection for trusted small pairs")
    if gaps["synthesis"]:
        decision = "Repair combined diagnostics before testing recipient decisions"
    elif gaps["larch_next"] or gaps["cedar_next"]:
        decision = "Build a blinded action trial of optional combined review versus ordinary inspection"
    else:
        decision = "Defer added review and probe overlapping writers at the destination"
    return dict(report, decision=decision)


def run(root):
    def read(path):
        return json.loads((root / path).read_text(encoding="utf-8"))

    return choose(read(TRACES), read(EXITS))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    try:
        print(json.dumps(run(parser.parse_args().repo), indent=2))
    except (OSError, KeyError, ValueError, TypeError, AttributeError) as error:
        parser.error(f"Evidence incomplete or malformed: {error}")
