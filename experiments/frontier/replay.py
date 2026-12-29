"""Return after a new experiment, before and after staging, then after unchanged regeneration."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import importlib.util
import subprocess
import sys


def exercise(module):
    with TemporaryDirectory() as directory:
        root = Path(directory)

        def git(*args):
            subprocess.run(["git", "-C", directory, *args], check=True)

        def read():
            capture = StringIO()
            with redirect_stdout(capture):
                status = module.run(root, "read-only")
            output = capture.getvalue()
            print(
                status,
                "named" if report in output else "unnamed",
                "old action shown" if action in output else "old action withheld",
            )

        git("init", "-q")
        (root / "docs").mkdir()
        (root / "trial.md").write_text("No evidence yet.")
        git("add", ".")
        action = "Repeat the recovery study."
        data = dict.fromkeys(module.FIELDS, "Pending")
        data.update(next=action, sources=["trial.md"])
        (root / module.BRIEF).write_text(module.render(root, data))
        report = "experiments/recovery/README.md"
        read()
        path = root / report
        path.parent.mkdir(parents=True)
        path.write_text(
            "Recovery study complete. Reopening twice duplicated the effect."
        )
        read()
        git("add", report)
        read()
        (root / module.BRIEF).write_text(module.render(root, data))
        read()


if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location("brief", sys.argv[1])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    exercise(module)
