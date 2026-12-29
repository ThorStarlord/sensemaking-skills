"""Replay the offline trials in separate interpreters to isolate adapter imports."""

import os
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
POSIX = pytest.mark.skipif(os.name != "posix", reason="JSON adapter requires fcntl")


@pytest.mark.parametrize(
    "script",
    [
        "a/check.py",
        pytest.param("c/check.py", marks=POSIX),
        pytest.param("probe.py", marks=POSIX),
        "producer.py",
        "restart_trial.py",
    ],
)
def test_currentness_trial(script):
    subprocess.run(
        [sys.executable, "-O", str(ROOT / "experiments/currentness" / script)],
        cwd=ROOT,
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
        check=True,
        timeout=30,
    )


def test_unknown_worker_mode_never_opens_queue(tmp_path):
    trial = ROOT / "experiments/currentness/restart_trial.py"
    result = subprocess.run(
        [sys.executable, str(trial), str(tmp_path), "resum"], capture_output=True
    )
    assert result.returncode != 0
    assert not list(tmp_path.iterdir())
