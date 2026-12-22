"""Compare a prior decision's Python premises between two supplied snapshots."""

import argparse
import ast
import difflib
import json
from pathlib import Path


def definitions(source, names):
    tree = ast.parse(source)
    result = {}
    for name in names:
        matches = [n for n in tree.body if isinstance(
            n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name]
        if len(matches) != 1:
            raise ValueError(f"missing or ambiguous definition: {name}")
        result[name] = ast.unparse(matches[0])
    return result


def reconsider(before, after, names):
    if not names:
        raise ValueError("select at least one premise")
    report = {"file_changed": before != after, "changes": {}}
    try:
        old, new = (definitions(s, names) for s in (before, after))
    except (SyntaxError, ValueError, RecursionError) as exc:
        return dict(report, status="unknown", reason=str(exc))
    for name in old:
        if old[name] != new[name]:
            report["changes"][name] = list(difflib.unified_diff(
                old[name].splitlines(), new[name].splitlines(), lineterm=""))
    status = "reconsider" if report["changes"] else "selected definitions unchanged"
    return dict(report, status=status)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("names", nargs="+")
    args = parser.parse_args()
    print(json.dumps(reconsider(args.before.read_text(encoding="utf8"),
                                args.after.read_text(encoding="utf8"), args.names), indent=2))
