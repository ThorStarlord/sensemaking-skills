"""Keep the preserved frontier examples executable and their claims testable."""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "experiments" / "frontier-capability"


def run(name):
    return subprocess.check_output(
        [sys.executable, "-O", str(LAB / name)], cwd=ROOT, text=True, timeout=30
    )


def test_original_observation_remains_reproducible():
    result = run("replay-ordinary-cycle2.py")
    assert "baseline: staged candidate visible = False" in result
    assert "patched: staged candidate visible = True" in result


def test_changed_request_is_rejected():
    result = run("changed-request.py")
    assert "recovery refused: action_id reused with different request" in result
    assert "destination retains one original effect: TR-001 review" in result
