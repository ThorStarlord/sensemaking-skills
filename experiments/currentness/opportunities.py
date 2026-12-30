"""Suggest reviewable paired experiments from a Git range. Never execute target code."""

import argparse
import json
from pathlib import PurePosixPath
import authoring
import discover
from retry import retry_draft
from discover import git


def scan(base):
    old, now = [
        git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}")
        .decode()
        .strip()
        for ref in (base, "HEAD")
    ]
    git("merge-base", "--is-ancestor", old, now)
    changed = (
        git(
            "diff",
            "--no-renames",
            "--diff-filter=M",
            "--name-only",
            "-z",
            old,
            now,
            "--",
            "*.py",
            "*.ts",
        )
        .decode(errors="surrogateescape")
        .split("\0")
    )
    paths = (
        git("ls-tree", "-rz", "--name-only", now)
        .decode(errors="surrogateescape")
        .split("\0")
    )
    tests = [
        p
        for p in paths
        if PurePosixPath(p).name.startswith("test_") and p.endswith(".py")
    ]
    previous = set(
        git("ls-tree", "-rz", "--name-only", old)
        .decode(errors="surrogateescape")
        .split("\0")
    )
    seen = {}
    current = set(paths)
    workflows = set(filter(None, changed))
    for path in current - previous | workflows:
        file = PurePosixPath(path)
        if file.parent.name == "deepseek_harness" and file.name in {
            "api.py",
            "client.py",
            "continuity.py",
        }:
            api = str(file.with_name("api.py"))
            if api in current:
                workflows.add(api)
    for path in sorted(workflows):
        file = PurePosixPath(path)
        match = None
        if path.endswith("/playtest.ts"):
            candidates = [p for p in paths if p.endswith(".test.ts")]
            token = b"__OHMYGAME_PLAYTEST__"
        elif path.endswith("/deepseek_harness/api.py"):
            candidates = tests
            token = b"load_checkpoint"
        elif file.parts[0] == "src" and path.endswith(".py"):
            candidates = [p for p in tests if p in changed or p not in previous]
            match = authoring.candidates(discover.discover(old, path))
            token = ("from " + ".".join(file.parts[1:-1]) + ".").encode()
        else:
            continue
        for test in candidates:
            source = git("cat-file", "blob", now + ":" + test)
            if token not in source:
                continue
            if path.endswith("/deepseek_harness/api.py"):
                results = retry_draft(
                    dict(workflow=path, base=old, head=now), test, previous, current
                )
            else:
                results = (
                    authoring.pairs(source, *match)
                    if match
                    else authoring.drafts(old, path, test)
                )
            for draft in results:
                key = (
                    draft.partition("\n")[2] if path.endswith("/playtest.ts") else draft
                )
                item = seen.setdefault(
                    key, dict(base=old, head=now, workflow=path, tests=[], draft=draft)
                )
                if test not in item["tests"]:
                    item["tests"].append(test)
    if git("rev-parse", "HEAD").decode().strip() != now:
        raise ValueError("HEAD changed during discovery")
    yield from seen.values()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument(
        "--generic",
        action="store_true",
        help="Scan Python changes without template matching. Report candidate evidence only.",
    )
    args = parser.parse_args()
    if args.generic:
        from affordances import scan as generic

        print(json.dumps(generic(args.base), indent=2))
    else:
        print(json.dumps(list(scan(args.base)), indent=2))
