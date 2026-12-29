"""Replay reviewed Python checks in a trusted local project, one writer at a time."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "operation", choices=["select", "resume", "advance", "probe", "extend"]
    )
    parser.add_argument("action", nargs="?")
    args = parser.parse_args()
    if bool(args.action) != (args.operation in ("advance", "probe", "extend")):
        parser.error("supply an action for advance, probe or extend")
    goal = Path("goal.json")
    record = Path("progress.json")
    selected = goal.read_bytes()
    plan = json.loads(selected)
    actions = plan["actions"]
    if not plan["goal"].strip() or not isinstance(actions, dict) or not actions:
        parser.error("expected goal and ordered check files with descriptions")
    for name, description in actions.items():
        if (
            Path(name).name != name
            or not name.endswith(".py")
            or not description.strip()
        ):
            parser.error("expected a local Python filename and a concrete effect")

    def snapshot():
        if goal.read_bytes() != selected:
            parser.error("goal changed during replay")
        return {
            "goal": plan,
            "checks": {n: digest(n) for n in actions},
        }

    if args.operation == "select":
        with_data = dict(snapshot(), done=[])
        with record.open("x", encoding="utf8") as stream:
            json.dump(with_data, stream, indent=2)
        return
    original = record.read_bytes()
    state = json.loads(original)
    done = state["done"]
    prior = state["goal"]
    old = list(prior["actions"])
    extending = args.operation == "extend"
    if extending:
        if (
            done != old
            or list(actions) != old + [args.action]
            or dict(plan, actions=dict(list(actions.items())[:-1])) != prior
        ):
            parser.error("only append one reviewed action to a completed commitment")
    elif prior != plan or old != list(actions) or done != old[: len(done)]:
        parser.error("selection changed, review the original commitment")
    print(plan["goal"], flush=True)
    pending = list(actions)[len(done) :]
    if args.action and pending[:1] != [args.action]:
        parser.error("outside selected next action")
    before = snapshot()
    failed = False
    for name in done + ([args.action] if args.action else []):
        if failed and name == args.action:
            break
        try:
            if extending and name == args.action:
                break
            if digest(name) != state["checks"][name]:
                raise ValueError("check changed")
            with tempfile.TemporaryDirectory() as cache:
                subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        "-X",
                        "pycache_prefix=" + cache,
                        "./" + name,
                    ],
                    env={**os.environ, "PYTHONOPTIMIZE": "0"},
                    timeout=60,
                    check=True,
                )
        except (ValueError, OSError, subprocess.SubprocessError) as error:
            print("STALE" if name in done else "MISSING", name, error)
            failed = True
        else:
            print("Verified", name, actions[name])
    if failed:
        parser.error("repair failed checks before advancing")
    if record.read_bytes() != original or snapshot() != before:
        parser.error("inputs changed during replay")
    if args.operation == "probe":
        print("Ready, progress unchanged")
        return
    if args.action:
        if any(before["checks"][n] != state["checks"][n] for n in old):
            parser.error("inputs changed during replay")
        if extending:
            state.update(before)
        else:
            done.append(args.action)
            pending.pop(0)
        with tempfile.NamedTemporaryFile(
            mode="w", dir=".", delete=False, encoding="utf8"
        ) as f:
            json.dump(state, f, indent=2)
        Path(f.name).replace(record)
    print(
        "Next: " + actions[pending[0]]
        if pending
        else "Selected checks complete. Evaluate the beneficiary outcome."
    )


if __name__ == "__main__":
    try:
        run()
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        sys.exit(f"Cannot continue: {exc}")
