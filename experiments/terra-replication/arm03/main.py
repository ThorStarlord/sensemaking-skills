#!/usr/bin/env python3
"""Read-only literal evidence finder for Auteur's canonical story layout."""

import argparse
import json
import sys
from pathlib import Path

import yaml


def search(root, term):
    root = Path(root)
    if not root.is_dir():
        raise ValueError(f"Story directory does not exist: {root}")
    if not term.strip():
        raise ValueError("Search term must not be blank")
    files = sorted(
        p
        for p in root.glob("chapter_*/scene_*/*")
        if p.name in ("expression.md", "realization.yaml") and p.is_file()
    )
    matches, warnings = [], []
    for path in files:
        relative = str(path.relative_to(root))
        if not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("source outside story")
        try:
            content = path.read_text(encoding="utf-8")
            if path.suffix == ".yaml":
                try:
                    yaml.safe_load(content)
                except yaml.YAMLError as exc:
                    warnings.append(
                        f"{relative}: invalid YAML ({exc.__class__.__name__}); searched as text"
                    )
            for number, line in enumerate(content.splitlines(), 1):
                if term.casefold() in line.casefold():
                    matches.append({"path": relative, "line": number, "text": line})
        except (OSError, UnicodeError) as exc:
            warnings.append(f"{relative}: could not read ({exc.__class__.__name__})")
    return {
        "status": "partial" if warnings else "complete",
        "term": term,
        "scope": "chapter_*/scene_*/expression.md and realization.yaml",
        "files_discovered": len(files),
        "matches": matches,
        "warnings": warnings,
        "interpretation": "Literal matches are leads, not established narrative consequences or canon.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story_directory")
    parser.add_argument(
        "--term", required=True, help="Literal case-insensitive text to find"
    )
    args = parser.parse_args(argv)
    try:
        result = search(args.story_directory, args.term)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main())
