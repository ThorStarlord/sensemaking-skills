"""Recreate an isolated experimental snapshot without the writer's text."""

from pathlib import Path
import subprocess
import sys


def restore(key, folder):
    if key not in list("abcdefgh"):
        raise ValueError(key)
    source = Path(__file__).resolve().parent / "builds"
    folder.mkdir()
    base = key if key < "d" else "b"
    tool = folder / "tool.py"
    tool.write_bytes((source / f"{base}.py.txt").read_bytes())
    for change in (["d"] if key in ("g", "h") else []) + ([key] if key >= "d" else []):
        subprocess.run(
            [
                "git",
                "apply",
                "--no-index",
                "--unidiff-zero",
                str(source / f"{change}.patch"),
            ],
            cwd=folder,
            check=True,
        )
    return tool


if __name__ == "__main__":
    restore(sys.argv[1], Path(sys.argv[2]))
