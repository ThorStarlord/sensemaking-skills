"""Replay the preserved ordinary-practice failure and candidate patch."""

from contextlib import redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
from pathlib import Path
import subprocess
import tempfile

BASE = "3d7c843d6b59346fa88799630cde39aac8aaae67"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def capture(module, root):
    data = dict.fromkeys(module.FIELDS, "Working interpretation")
    data.update(next="Run the comparison again.", sources=["trial.md"])
    preview = StringIO()
    with redirect_stdout(preview):
        module.run(root, "read-only", data)
    token = preview.getvalue().rsplit("Preview SHA256 ", 1)[1].split()[0]
    with redirect_stdout(StringIO()):
        module.run(root, "assessment", data, token)
    report = root / "experiments/retry/README.md"
    report.parent.mkdir(parents=True)
    report.write_text("Comparison finished; do not repeat.")
    subprocess.run(["git", "-C", str(root), "add", str(report)], check=True)
    preview = StringIO()
    with redirect_stdout(preview):
        module.run(root, "read-only", data)
    token = preview.getvalue().rsplit("Preview SHA256 ", 1)[1].split()[0]
    with redirect_stdout(StringIO()):
        module.run(root, "development", data, token)
    output = StringIO()
    with redirect_stdout(output):
        status = module.run(root, "read-only")
    text = output.getvalue()
    if status != 0 or "Run the comparison again." not in text:
        raise AssertionError((status, text))
    return 'Staged candidate "experiments/retry/README.md"' in text


def load(path, name):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


with tempfile.TemporaryDirectory() as temp:
    tmp = Path(temp)
    source = subprocess.check_output(
        [
            "git",
            "-C",
            str(ROOT),
            "show",
            f"{BASE}:src/sensemaking_skills/development_brief.py",
        ]
    )
    code = tmp / "code"
    (code / "src/sensemaking_skills").mkdir(parents=True)
    file = code / "src/sensemaking_skills/development_brief.py"
    file.write_bytes(source)
    before = load(file, "before")
    subprocess.run(
        [
            "git",
            "apply",
            "--no-index",
            "--unidiff-zero",
            str(HERE / "ordinary-cycle2.patch"),
        ],
        cwd=code,
        check=True,
    )
    # Load the patched code in a separate path to avoid stale bytecode.
    patched = tmp / "patched.py"
    patched.write_bytes(file.read_bytes())
    after = load(patched, "after")
    for name, module, expected in [
        ("baseline", before, False),
        ("patched", after, True),
    ]:
        repo = tmp / name
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        (repo / "docs").mkdir()
        (repo / "trial.md").write_text("First observation")
        subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
        found = capture(module, repo)
        print(f"{name}: staged candidate visible = {found}")
        if found != expected:
            raise SystemExit(f"{name}: unexpected result")
