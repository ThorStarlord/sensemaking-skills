"""Run with PYTHONPATH pointing to the trial arm's SDK src. Local fixtures only."""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from deepseek_harness.continuity import SessionCheckpoint, save_checkpoint


def check_report(output, code, prefix):
    """Accept the four archived wire formats, including adaptive JSON lines."""
    try:
        rows = json.loads(output)
    except json.JSONDecodeError:
        rows = [json.loads(line) for line in output.splitlines()]
    if isinstance(rows, dict):
        rows = rows["sessions"]["session"]
    if len(rows) != 2:
        raise ValueError("expected both snapshots")
    if "blockers" in rows[0]:
        if code != 1 or not all(
            any(reason.startswith("Conflicting snapshots for one receipt") for reason in row["blockers"])
            for row in rows
        ):
            raise ValueError("expected explicit conflict holds on both snapshots")
        return
    relations = []
    for row in rows:
        if "same_receipt" in row:
            comparison, = row["same_receipt"]
            relations.append(comparison["event_history"])
        else:
            comparison, = row["comparisons"]
            relations.append(comparison["relation"])
    expected = (
        (["shorter", "extends"], ["shorter_prefix", "longer_prefix"])
        if prefix else (["diverged"] * 2, ["divergent_events"] * 2)
    )
    if code != 0 or relations not in expected:
        raise ValueError("unexpected exit status or snapshot relationships")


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
            if [f.read_bytes() for f in files] != before:
                raise RuntimeError("review modified the inputs")
            if "PRIVATE-CANARY" in result.stdout + result.stderr:
                raise RuntimeError("private response disclosed")
            check_report(result.stdout, result.returncode, names[0] == "early")
            print(names, result.returncode, result.stdout.replace(directory, "<tmp>").strip())


if __name__ == "__main__":
    probe(sys.argv[1])
