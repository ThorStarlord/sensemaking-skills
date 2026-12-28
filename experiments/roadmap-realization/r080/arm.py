"""Read-only replay of explicit file triggers present before each change."""

import argparse
import collections
import json
import re
import subprocess


def triggers(pack):
    for c in pack.get("claims", []):
        if c.get("kind") not in ("alternative", "opportunity"):
            continue
        a = c.get("attributes", {})
        a = a.get("continuity_v1", a)
        when = " ".join(str(a.get(k, "")) for k in ("revisit_when", "reconsider_when"))
        paths = set(
            re.findall(r"(?<![\w:])file:([\w./-]+\.py)(?=[\s,;)]|\.(?:\s|$)|$)", when)
        )
        yield c["kind"], c["id"], paths


def decide(events):
    if not events:
        return "Defer automatic alerts. Sample dormant alternatives manually at planning time."
    return (
        "Blind-review candidate changes against ordinary notes before building alerts."
    )


def run(repo, count):
    def git(*args):
        return subprocess.check_output(
            ["git", "--no-replace-objects", "-C", repo, *args]
        )

    history = (
        git("rev-list", "--first-parent", "-n", str(count + 1), "HEAD")
        .decode()
        .splitlines()
    )
    if len(history) < 2:
        raise ValueError("Need at least one parent edge")
    cache = {}

    def records(commit):
        tree = git("ls-tree", commit + ":.sensemaking/knowledge")
        for line in tree.splitlines():
            meta, path = line.split(b"\t", 1)
            if path.endswith(b".json"):
                oid = meta.split()[-1]
                if oid not in cache:
                    cache[oid] = list(
                        triggers(json.loads(git("cat-file", "blob", oid)))
                    )
                yield from cache[oid]

    head = collections.Counter((k, bool(paths)) for k, _, paths in records(history[0]))
    events = []
    exposed = set()
    for tip, base in zip(history, history[1:]):
        changed = set(
            git("diff", "--no-renames", "--name-only", "-z", base, tip)
            .decode()
            .split("\0")
        )
        for kind, key, paths in records(base):
            if paths:
                exposed.add(key)
            for path in sorted(paths & changed):
                events.append(dict(commit=tip, kind=kind, id=key, path=path))
    return dict(
        head=history[0],
        edges=len(history) - 1,
        inventory={
            k: dict(total=head[k, True] + head[k, False], file_refs=head[k, True])
            for k in ("alternative", "opportunity")
        },
        distinct_watchers=len(exposed),
        matched_changes=len({e["commit"] for e in events}),
        candidates=events,
        decision=decide(events),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo")
    parser.add_argument("--count", type=int, default=40)
    args = parser.parse_args()
    if args.count < 1:
        parser.error("count must be positive")
    print(json.dumps(run(args.repo, args.count), indent=2))
