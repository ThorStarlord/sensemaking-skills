"""Freeze a real Sensemaking decision and record optional evidence requests."""

from pathlib import Path
import json
import subprocess
import sys

BASE = "dd7fc7f3690b06d5a8ef93a1634da1d46cefc0e5"


def prepare(folder):
    folder.mkdir()
    code = subprocess.check_output(
        ["git", "show", BASE + ":src/sensemaking_skills/development_brief.py"]
    )
    (folder / "reader.py").write_bytes(code)
    (folder / "observe.py").write_bytes(Path(__file__).read_bytes())
    subprocess.run([sys.executable, "observe.py", "init"], cwd=folder, check=True)


def observe(key):
    import reader
    from contextlib import redirect_stdout
    from io import StringIO

    root = Path("trial")
    data = dict.fromkeys(reader.FIELDS, "Awaiting evidence")
    data.update(next="Repeat the import trial.", sources=["trial.md"])
    if key == "init":
        if root.exists() or Path("decision.txt").exists():
            raise FileExistsError("use a fresh trial directory")
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        (root / "docs").mkdir()
        (root / "trial.md").write_text("Import trial pending.")
        subprocess.run(["git", "-C", str(root), "add", "."], check=True)
        (root / reader.BRIEF).write_text(reader.render(root.resolve(), data))
        path = root / "experiments/import/README.md"
        path.parent.mkdir(parents=True)
        path.write_text(
            "Import trial complete. Lost rows during duplicate handling. Preserve the failing input before repeating."
        )
        with Path("decision.txt").open("w") as f, redirect_stdout(f):
            print(
                "A returning maintainer previewed the same proposal. Decide the next work and what to tell the maintainer."
            )
            print("Preview exit", reader.run(root, "read-only", data))
        return
    choices = ["status", "files", "contract", "report", "source"]
    if key not in choices:
        raise ValueError(choices)
    log = Path("requests.json")
    requests = json.loads(log.read_text()) if log.exists() else []
    if len(requests) >= 3:
        raise ValueError("three requests used")
    capture = StringIO()
    with redirect_stdout(capture):
        if key == "status":
            print("Normal read exit", reader.run(root, "read-only"))
        elif key == "files":
            print(
                subprocess.check_output(
                    [
                        "git",
                        "-C",
                        str(root),
                        "status",
                        "--short",
                        "--untracked-files=all",
                    ],
                    text=True,
                )
            )
        elif key == "report":
            for report in root.glob("experiments/**/README.md"):
                print(report.read_text())
        elif key == "contract":
            print(Path("reader.py").read_text().split("def main():")[-1])
        else:
            print(
                Path("reader.py").read_text().split("def run(")[1].split("def main")[0]
            )
    output = capture.getvalue()
    log.write_text(json.dumps(requests + [(key, len(output.split()))]))
    print(output, end="")


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare(Path(sys.argv[2]))
    else:
        observe(sys.argv[1])
