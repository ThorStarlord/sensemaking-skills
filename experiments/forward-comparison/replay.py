"""Run frozen, trusted prototypes on the same synthetic SDK checkpoint shapes."""

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ARMS = ("larch", "cedar", "larch_next", "cedar_next", "synthesis")


def window(receipt, *events):
    return dict(
        schema_version=1,
        session_id="root",
        receipt_id=receipt,
        receipt_kind="prompt",
        status="completed",
        notifications=list(events),
    )


def event(finish=False, parent="root"):
    payload = dict(parentSessionId=parent, childSessionId="child")
    if finish:
        payload.update(
            provider="local", agentId="child", status="ok", stopReason="completed"
        )
    return dict(
        method="subagent.finished" if finish else "subagent.started", payload=payload
    )


start, end = event(), event(True)
CASES = {
    "complete": [window("a", start, end)],
    "missing": [window("a", start)],
    "prefix": [window("a", start), window("a", start, end)],
    "later": [window("a", start), window("b", end)],
    "mixed": [window("a", start), window("a", start), window("b", end)],
    "conflict": [window("a", start), window("a", end)],
    "reparent": [window("a", start, event(parent="other"), end)],
    "repeat": [window("a", start, start, end, end)],
    "empty": [window("a")],
    "abnormal": [
        window(
            "a",
            start,
            {
                "method": "subagent.finished",
                "payload": {**end["payload"], "stopReason": "max-tokens"},
            },
        )
    ],
}


def replay(arm):
    with TemporaryDirectory() as directory:
        root = Path(directory)
        program = HERE / "supervise.py" if arm == "synthesis" else "watch.py"
        if arm != "synthesis":
            subprocess.run(
                ["git", "apply", str(HERE / f"{arm}.patch")], cwd=root, check=True
            )
            subprocess.run([sys.executable, "-m", "unittest"], cwd=root, check=True)
        results = {}
        for case, windows in CASES.items():
            files = []
            for index, data in enumerate(windows):
                path = root / f"{index}.json"
                path.write_text(json.dumps(data), encoding="utf8")
                files.append(path)
            trial = subprocess.run(
                [sys.executable, program, *files],
                cwd=root,
                text=True,
                capture_output=True,
            )
            if trial.returncode not in (0, 1, 2) or "Traceback" in trial.stderr:
                raise RuntimeError(trial.stderr)
            results[case] = trial.returncode
        return results


if __name__ == "__main__":
    print(json.dumps({arm: replay(arm) for arm in ARMS}, indent=2))
