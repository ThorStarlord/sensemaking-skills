"""Prepare one independent reading. Use a fresh directory for every reader."""

from pathlib import Path
import sys

SOURCE = "docs/qualification-evidence/host-agent-chapter-review-20261215/accepted-final-v7-disposable.md"
PROPOSAL = """Nessa saw how to solve it. She copied the dates onto separate lines and left the square blank. “Read it now.”

The neighbor ran a finger down the sheet. “It ends, then this one has nothing, then that comes later.”

“Yes,” Nessa said."""


def prepare(repo, folder):
    lines = (repo / SOURCE).read_text(encoding="utf8").splitlines()
    folder.mkdir()
    for start in range(1, len(lines) + 1, 10):
        end = min(start + 9, len(lines))
        (folder / f"{start:03}-{end:03}.txt").write_text(
            "\n".join(lines[start - 1 : end]), encoding="utf8"
        )
    (folder / "edit.txt").write_text(
        "Replace lines 153–163 to improve pace while preserving the scene.\n\nCurrent\n"
        + "\n".join(lines[152:163])
        + "\n\nProposed\n"
        + PROPOSAL,
        encoding="utf8",
    )


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
