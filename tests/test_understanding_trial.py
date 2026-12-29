from pathlib import Path
import subprocess
import sys

LAB = Path(__file__).resolve().parents[1] / "experiments/understanding"


def test_identical_preview_cannot_resolve_report_identity(tmp_path):
    packets = []
    for mode, run_id in (("same", "Q17"), ("other", "Q16")):
        folder = tmp_path / mode
        subprocess.run(
            [sys.executable, str(LAB / "rival.py"), str(folder), mode], check=True
        )
        packets.append((folder / "decision.txt").read_text())
        assert (folder / "trial.md").read_text().startswith("Run Q17.")
        assert (
            (folder / "experiments/import/README.md")
            .read_text()
            .startswith(f"Run {run_id}.")
        )
    assert packets[0] == packets[1]
    assert "Local change" in packets[0] and "Preview exit 0" in packets[0]
    assert "missing rows" not in packets[0]
