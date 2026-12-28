"""Reconstruct read-only study packets from the frozen target."""

from pathlib import Path
import subprocess
import sys

BASE = "68844a963447bfa8fcf51536c0d0abbc02519f6a"


def source(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"]).decode("utf8")


def packets():
    original = source("docs/development-brief.md")
    lines = original.splitlines(True)
    note = lines.pop(41)
    assert note.startswith("[Four roadmap realizations]") and lines[17].startswith(
        "**Next use"
    )
    lines.insert(17, note)
    moved = "".join(lines)
    lines[18] = (
        "**Next use and recovery.** Before another retry comparison, trace whether the original authority and action survive delegation at the producer. Check the prior realization and design a discriminating control.\n"
    )
    return {
        "A": original,
        "B": moved,
        "C": "".join(lines),
        "D": "".join(original.splitlines(True)[2:38]),
        "E": source("experiments/roadmap-realization/README.md"),
    }


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=False)
    for key, content in packets().items():
        (folder / key).write_text(content, encoding="utf8")
