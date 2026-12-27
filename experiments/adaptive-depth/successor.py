"""Run with the SDK and one successor's decision module on PYTHONPATH."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from deepseek_harness import SessionCheckpoint, save_checkpoint
from decision import decide, review


def exercise(root, case):
    ledger = root / "ledger.json"
    paths = [root / "a.json", root / "b.json"]
    snapshot = SessionCheckpoint("s", "interrupted", receipt_kind="prompt", receipt_id="r",
                                 final_response="PRIVATE-CANARY", events=[{"type": "turn/end"}])
    save_checkpoint(snapshot, paths[0])
    if case == "mixed":
        snapshot.session_id = "other"
    save_checkpoint(snapshot, paths[1])
    entry = dict(session="s", receipt="r", state="pending")
    done = dict(entry, state="committed")
    rows = {"missing": [], "conflict": [entry, done], "committed": [done]}.get(case, [entry])
    ledger.write_text(json.dumps(rows))
    original = [p.read_bytes() for p in paths + [ledger]]
    encoded = json.dumps(review(paths, ledger))
    if original != [p.read_bytes() for p in paths + [ledger]]:
        raise ValueError("review mutated input")
    if "PRIVATE-CANARY" in encoded:
        raise ValueError("private token")
    if case == "late":
        ledger.write_text(json.dumps([done]))
    if case == "unrelated":
        ledger.write_text(json.dumps([entry, dict(done, session="other")]))
    if case == "peer":
        snapshot.final_response = "later evidence"
        save_checkpoint(snapshot, paths[1])
    before = [p.read_bytes() for p in paths + [ledger]]
    result = decide(json.loads(encoded), paths, ledger)
    if before != [p.read_bytes() for p in paths + [ledger]]:
        raise ValueError("mutation")
    return result


if __name__ == "__main__":
    expected = {"pending": "continue", "committed": "skip", "missing": "hold",
                "conflict": "hold", "mixed": "hold", "late": "skip",
                "peer": "hold", "unrelated": "continue"}
    failures = []
    for name, wanted in expected.items():
        with TemporaryDirectory() as directory:
            try:
                actual = exercise(Path(directory), name)
            except Exception as exc:
                actual = "error " + type(exc).__name__
            print(name, actual)
            if actual != wanted:
                failures.append(name)
    if failures:
        raise SystemExit("unexpected outcomes: " + ", ".join(failures))
