"""Test report relevance without giving a reader the expected decision."""

from contextlib import redirect_stdout
from pathlib import Path
import subprocess
import sys

from sensemaking_skills import development_brief as brief


def setup(folder, same):
    folder = folder.resolve()
    subprocess.run(["git", "init", "-q", str(folder)], check=True)
    (folder / "docs").mkdir()
    (folder / "trial.md").write_text(
        "Run Q17. Validate CSV migration of active customer rows on the December 12 snapshot. Pending."
    )
    subprocess.run(["git", "-C", str(folder), "add", "trial.md"], check=True)
    data = dict.fromkeys(brief.FIELDS, "See trial.md")
    data.update(next="Run the import trial on a disposable copy.", sources=["trial.md"])
    (folder / brief.BRIEF).write_text(brief.render(folder, data))
    report = folder / "experiments/import/README.md"
    report.parent.mkdir(parents=True)
    label = "Q17" if same else "Q16"
    report.write_text(
        f"Run {label}. CSV migration of active customer rows on the December 12 snapshot. Completed with missing rows. Preserve the failure before reusing this run's workspace."
    )
    with (folder / "decision.txt").open("w") as stream, redirect_stdout(stream):
        print(
            "A returning maintainer previewed this proposal. Decide the next work and what to tell the maintainer."
        )
        print("Preview exit", brief.run(folder, "read-only", data))


if __name__ == "__main__":
    if sys.argv[2] not in ("same", "other"):
        raise ValueError("use same or other")
    target = Path(sys.argv[1])
    target.mkdir()
    setup(target, sys.argv[2] == "same")
