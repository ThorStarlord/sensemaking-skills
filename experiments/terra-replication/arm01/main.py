#!/usr/bin/env python3
"""Read-only scene evidence inventory for an Auteur-style story directory."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import yaml


def inventory(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("story path must be a directory")
    scenes, warnings = [], []
    for path in sorted(root.glob("chapter_*/scene_*/realization.yaml")):
        relative = path.relative_to(root).as_posix()
        try:
            if not path.resolve(strict=True).is_relative_to(root):
                warnings.append(f"{relative}: resolves outside story; skipped")
                continue
            data = path.read_bytes()
            record = yaml.safe_load(data)
            if not isinstance(record, dict):
                warnings.append(f"{relative}: expected a YAML mapping; skipped")
                continue
            scene = {
                "source": relative,
                "sha256": hashlib.sha256(data).hexdigest(),
                "metadata": record,
            }
            expression = path.parent / "expression.md"
            if expression.exists():
                if not expression.resolve(strict=True).is_relative_to(root):
                    warnings.append(
                        f"{expression.relative_to(root).as_posix()}: resolves outside story; skipped"
                    )
                else:
                    raw = expression.read_bytes()
                    scene["expression"] = {
                        "source": expression.relative_to(root).as_posix(),
                        "sha256": hashlib.sha256(raw).hexdigest(),
                        "bytes": len(raw),
                    }
            scenes.append(scene)
        except (OSError, yaml.YAMLError) as exc:
            warnings.append(f"{relative}: {exc}")
    return {
        "story": str(root),
        "scenes": scenes,
        "warnings": warnings,
        "interpretation": "Source inventory only; no claims about narrative impact or completeness.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story_dir")
    args = parser.parse_args(argv)
    try:
        result = inventory(args.story_dir)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
