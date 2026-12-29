"""Read-only author review. Compare complete drafts alongside a persistent editorial question."""

import argparse
from difflib import unified_diff
from pathlib import Path
import re

MARKER = re.compile(r"<!-- auteur:(end-)?chapter id=([^ >]+)(?: [^>]*)? -->")


def read(path):
    book = {}
    active = None
    boundary = "preamble"
    outside = {boundary: []}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        marker = MARKER.fullmatch(line.strip())
        if marker:
            end, key = marker.groups()
            if end and active == key:
                boundary = f"after-{key}"
                outside[boundary] = []
                active = None
            elif not end and active is None and key not in book:
                active = key
                book[key] = []
            else:
                raise ValueError(f"ambiguous chapter marker in {path}")
        elif line.strip().startswith(
            ("<!-- auteur:chapter ", "<!-- auteur:end-chapter ")
        ):
            raise ValueError("malformed chapter")
        elif active:
            book[active].append(line)
        else:
            outside[boundary].append(line)
    if active or not book:
        raise ValueError("expected complete marked chapters")
    return book, outside


def review(old, new, question, terms, context="full"):
    if not question.strip() or not terms or any(not t.strip() for t in terms):
        raise ValueError("supply a question and nonempty terms")
    before, pre = read(old)
    after, post = read(new)
    yield question
    yield "Earlier evidence (selected passages, incomplete)"
    found = False
    for key, lines in before.items():
        following = False
        for i, line in enumerate(lines, 1):
            if any(term.casefold() in line.casefold() for term in terms):
                found = True
                yield f"{key}:{i} {line}"
                following = context == "full"
            elif following and line.strip():
                yield f"{key}:{i} (following) {line}"
                following = False
    if not found:
        yield "No match. Check the terms."
    if context != "minimal":
        yield "Chapter openings in current order (check intervening events)"
        for key, body in after.items():
            opening = next(
                (
                    line
                    for line in body
                    if line.strip() and not line.lstrip().startswith(("#", "<!--"))
                ),
                "",
            )
            yield f"{key} {opening[:160]}"
    yield "All changes (including passages without search terms)"
    if list(before) != list(after):
        yield f"Order or membership {list(before)} -> {list(after)}"
    for key in dict.fromkeys([*before, *after]):
        yield from unified_diff(
            before.get(key, []),
            after.get(key, []),
            f"prior/{key}",
            f"current/{key}",
            n=1,
            lineterm="",
        )
    for boundary in dict.fromkeys([*pre, *post]):
        yield from unified_diff(
            pre.get(boundary, []),
            post.get(boundary, []),
            f"prior/outside/{boundary}",
            f"current/outside/{boundary}",
            lineterm="",
        )
    yield "Which earlier choice does the change preserve or overturn? Check marker metadata separately."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prior", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument(
        "intent", type=Path, help="First line question, then one search term per line"
    )
    parser.add_argument(
        "--context", choices=["minimal", "openings", "full"], default="full"
    )
    args = parser.parse_args()
    lines = args.intent.read_text(encoding="utf8").splitlines()
    if len(lines) < 2:
        parser.error("expected question and at least one term")
    print(
        *review(args.prior, args.current, lines[0], lines[1:], args.context), sep="\n"
    )
