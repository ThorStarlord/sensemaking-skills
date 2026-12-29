"""Exercise the integrated successor scenario from this repository."""
from pathlib import Path
import subprocess
import sys

subprocess.run(
    [sys.executable, "-m", "pytest", "-q", "tests/test_realizing_capabilities.py"],
    cwd=Path(__file__).resolve().parents[2],
    check=True,
)
