"""Restore one isolated builder's files in a new directory."""

from pathlib import Path
import subprocess
import sys

BASE = "78451ec5c9f583b0582fa6d372155f92b43345b8"


def restore(arm, cycle, output):
    if arm not in {"ordinary", "guided"} or cycle not in {"1", "2"}:
        raise ValueError("expected ordinary|guided 1|2 NEW_DIRECTORY")
    patch = Path(__file__).resolve().parent / arm / f"{cycle}.patch"
    output.mkdir()
    for path in (
        "src/sensemaking_skills/development_brief.py",
        "tests/test_development_brief.py",
    ):
        content = subprocess.check_output(["git", "show", f"{BASE}:{path}"])
        (output / Path(path).name).write_bytes(
            content.replace(
                b"from sensemaking_skills.development_brief", b"from development_brief"
            )
        )
    subprocess.run(
        ["git", "apply", "--no-index", "--unidiff-zero", str(patch)],
        cwd=output,
        check=True,
    )


if __name__ == "__main__":
    restore(sys.argv[1], sys.argv[2], Path(sys.argv[3]))
