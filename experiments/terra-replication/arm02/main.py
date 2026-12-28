#!/usr/bin/env python3
"""Find literal evidence for a revision in a local story directory."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

# Derived reports and candidate proposals are deliberately excluded.
EXCLUDED = {"reasoning", "reconciliation", "proposals", ".git", "__pycache__"}
SUFFIXES = {".md", ".yaml", ".yml"}


def scan(root, terms):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("story directory does not exist or is not a directory")
    if not terms or any(
        not term.strip() or "\n" in term or "\r" in term for term in terms
    ):
        raise ValueError("provide at least one nonempty, single-line search term")
    results, errors = [], []
    paths = sorted(root.rglob("*"), key=lambda p: p.relative_to(root).as_posix())
    for path in paths:
        rel = path.relative_to(root)
        if any(part in EXCLUDED or part.startswith(".") for part in rel.parts):
            continue
        if (
            path.is_symlink()
            or not path.is_file()
            or path.suffix.lower() not in SUFFIXES
        ):
            continue
        try:
            data = path.read_bytes()
            content = data.decode("utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append({"path": rel.as_posix(), "error": str(exc)})
            continue
        matches = []
        for number, line in enumerate(content.splitlines(), 1):
            found = [term for term in terms if term.casefold() in line.casefold()]
            if found:
                matches.append({"line": number, "text": line, "terms": found})
        if matches:
            results.append(
                {
                    "path": rel.as_posix(),
                    "sha256": hashlib.sha256(data).hexdigest(),
                    "matches": matches,
                }
            )
    return {
        "kind": "literal_revision_evidence",
        "status": "derived_noncanonical",
        "limitations": "Literal case-insensitive matches only; not a dependency graph or a completeness claim.",
        "terms": terms,
        "files": results,
        "errors": errors,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story_directory")
    parser.add_argument(
        "--term",
        action="append",
        required=True,
        help="Literal phrase; repeat for alternatives",
    )
    args = parser.parse_args(argv)
    try:
        report = scan(args.story_directory, args.term)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
