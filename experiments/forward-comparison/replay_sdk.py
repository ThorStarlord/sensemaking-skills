"""Run the second model pair on SDK-serialized interruptions and delegations."""

import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from deepseek_harness.continuity import SessionCheckpoint, RecoveryRecord
from replay import CASES, HERE, window, start, end


def evaluate(arm):
    with TemporaryDirectory() as folder:
        root = Path(folder)
        subprocess.run(
            ["git", "apply", str(HERE / f"{arm}.patch")], cwd=root, check=True
        )
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(map(str, [root, *sys.path])))
        subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=root,
            env=env,
            stdout=sys.stderr,
            check=True,
        )
        command = (
            ["dsh_supervisor.py", "--json"]
            if arm.startswith("fir")
            else ["session_supervisor.py"]
        )
        first = SessionCheckpoint.from_dict(window("old", start, end))
        first.recoveries.append(RecoveryRecord("tool", "example", "detached"))
        trials = dict(CASES, history=[first.to_dict(), window("new", start, end)])
        reports = {}
        for name, data in trials.items():
            files = []
            for index, sample in enumerate(data):
                checkpoint = SessionCheckpoint.from_dict(sample)
                checkpoint.final_response = "root reply"
                filename = f"{index}.json"
                (root / filename).write_text(
                    json.dumps(checkpoint.to_dict()), encoding="utf8"
                )
                files.append(filename)
            proc = subprocess.run(
                [sys.executable, *command, *files],
                cwd=root,
                env=env,
                text=True,
                capture_output=True,
                check=True,
            )
            reports[name] = json.loads(proc.stdout)
        return reports


if __name__ == "__main__":
    print(
        json.dumps(
            {
                arm: evaluate(arm)
                for arm in ("fir27", "maple27", "fir27next", "maple27next")
            },
            indent=2,
        )
    )
