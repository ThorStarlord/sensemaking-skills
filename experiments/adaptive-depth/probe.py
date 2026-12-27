"""Run with PYTHONPATH pointing to the trial arm's SDK src. Local fixtures only."""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from deepseek_harness.continuity import SessionCheckpoint, save_checkpoint


def probe(module):
    with TemporaryDirectory() as directory:
        root = Path(directory)
        for name, events in (("early", ["a"]), ("late", ["a", "b"]), ("fork", ["a", "c"])):
            snapshot = SessionCheckpoint(
                "session", "interrupted", receipt_kind="prompt", receipt_id="same",
                events=[{"type": "assistant/message", "text": x} for x in events],
                final_response="PRIVATE-CANARY", workspace_path=directory,
            )
            save_checkpoint(snapshot, root / (name + ".json"))
        for names in (["early", "late"], ["late", "fork"], ["fork", "late"]):
            files = [root / (name + ".json") for name in names]
            before = [f.read_bytes() for f in files]
            result = subprocess.run(
                [sys.executable, "-m", "deepseek_harness." + module, *files, "--json"],
                capture_output=True, text=True, timeout=15, cwd=root,
            )
            assert [f.read_bytes() for f in files] == before
            assert "PRIVATE-CANARY" not in result.stdout + result.stderr
            assert result.stdout.strip(), result.stderr
            expected = "shorter" if names[0] == "early" else "diverg"
            assert expected in result.stdout or "Conflicting snapshots" in result.stdout
            assert result.returncode in (0, 1)
            try:
                json.loads(result.stdout)
            except json.JSONDecodeError:
                for line in result.stdout.splitlines():
                    json.loads(line)
            print(names, result.returncode, result.stdout.replace(directory, "<tmp>").strip())


if __name__ == "__main__":
    probe(sys.argv[1])
