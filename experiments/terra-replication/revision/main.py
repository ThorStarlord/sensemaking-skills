#!/usr/bin/env python3
"""Compare story snapshots and prepare a review queue."""

import argparse
import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

SCENE = re.compile(r"^chapter_(\d+)/scene_(\d+)/(expression\.md|realization\.yaml)$")
EXCLUDED = {"reasoning", "reconciliation", "proposals", ".git", "__pycache__"}


def read_snapshot(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError(f"Not a story directory: {root}")
    files, errors = {}, []
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if any(x in EXCLUDED or x.startswith(".") for x in rel.parts):
            continue
        if (
            p.is_symlink()
            or not p.is_file()
            or p.suffix.lower() not in {".md", ".yaml", ".yml"}
        ):
            continue
        try:
            raw = p.read_bytes()
            files[rel.as_posix()] = {
                "lines": raw.decode("utf-8").splitlines(),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
        except (OSError, UnicodeError) as exc:
            errors.append({"path": rel.as_posix(), "error": type(exc).__name__})
    return files, errors


def numbered(lines, offset=0):
    return [{"line": i + offset + 1, "text": line} for i, line in enumerate(lines)]


def scene(path):
    m = SCENE.fullmatch(path)
    return (int(m[1]), int(m[2])) if m else None


def compare(before, after, term):
    if not term.strip() or "\n" in term or "\r" in term:
        raise ValueError("Term must be nonempty and single-line")
    old, old_errors = read_snapshot(before)
    new, new_errors = read_snapshot(after)
    changes, anchors = [], []
    unavailable = {e["path"] for e in old_errors + new_errors}
    for path in sorted((old.keys() | new.keys()) - unavailable):
        a, b = old.get(path), new.get(path)
        if a and b and a["sha256"] == b["sha256"]:
            continue
        al, bl = a["lines"] if a else [], b["lines"] if b else []
        hunks = []
        for group in difflib.SequenceMatcher(
            None, al, bl, autojunk=False
        ).get_grouped_opcodes(2):
            hunks.append(
                {
                    "before": numbered(al[group[0][1] : group[-1][2]], group[0][1]),
                    "after": numbered(bl[group[0][3] : group[-1][4]], group[0][3]),
                }
            )
        changes.append(
            {
                "path": path,
                "state": "modified" if a and b else "removed" if a else "added",
                "before_sha256": a["sha256"] if a else None,
                "after_sha256": b["sha256"] if b else None,
                "hunks": hunks,
            }
        )
        if scene(path):
            anchors.append(scene(path))
    start = min(anchors) if anchors else None
    queue = []
    for path, record in sorted(new.items()):
        position = scene(path)
        if start is not None and position is not None and position > start:
            hits = [
                i + 1
                for i, line in enumerate(record["lines"])
                if term.casefold() in line.casefold()
            ]
            queue.append(
                {
                    "path": path,
                    "sha256": record["sha256"],
                    "term_lines": hits,
                    "lines": numbered(record["lines"]),
                }
            )
    hits = []
    for path, record in sorted(new.items()):
        lines = [
            x
            for x in numbered(record["lines"])
            if term.casefold() in x["text"].casefold()
        ]
        if lines:
            hits.append({"path": path, "sha256": record["sha256"], "lines": lines})
    errors = [{"snapshot": "before", **e} for e in old_errors] + [
        {"snapshot": "after", **e} for e in new_errors
    ]
    return {
        "status": "partial" if errors else "complete",
        "term": term,
        "guidance": "Review every change, then later scene files for possible consequences; keyword hits are optional leads. Ordering is by chapter and scene number, not a dependency graph. No semantic completeness is claimed.",
        "changed_files": changes,
        "later_scene_review": queue,
        "after_literal_hits": hits,
        "warnings": errors,
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("--term", required=True)
    args = p.parse_args(argv)
    try:
        report = compare(args.before, args.after, args.term)
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main())
